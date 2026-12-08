#!/usr/bin/env python3
"""Measure how much each setting of a ClimaSense board warms its SHT45, over MQTT.

    python firmware/tools/self_heating.py run --device ID --out DIR [--repeat N] [--dwell MIN] [--sequence A,B,...]
    python firmware/tools/self_heating.py restore --device ID --out DIR
    python firmware/tools/self_heating.py analyse DIR [--window MIN]
    python firmware/tools/self_heating.py plot DIR FILE.png          (needs matplotlib)

`run` switches the board between BASE, the coolest settings (SGP41 off, SCD41 off, tag scan off,
Wi-Fi power save max), and one test setting at a time, with BASE between every two tests, each for
--dwell minutes (30). It logs the board's messages (no tag sightings, log lines or network
details) to DIR/log.jsonl, every switch with the board's answer to DIR/events.jsonl, and the board's settings before the first switch to
DIR/original-config.json; at the end, or on Ctrl-C, it sets those settings again. Run it again
with the same DIR after an interruption: it appends, and keeps the original settings it saved
first. On Windows it keeps the PC from sleeping while it runs (the screen may still turn off).

`analyse` takes the last --window minutes (12) of every segment, at least 10 minutes after the
switch, and gives each test's effect as its mean minus the mean of the two BASE segments around it,
which cancels a steady drift of the room. Times listed in DIR/exclude.txt are left out, one span per
line: "2026-12-04T07:08 2026-12-04T08:45 window open" (local time) or two Unix times.

The broker comes from broker.ini next to this script, or CLIMASENSE_MQTT_HOST (see ota_rollout.py).
Procedure and results: docs/research/self-heating-compensation.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import statistics
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ota_rollout import MqttClient, MqttError, broker_from  # noqa: E402

# The settings the experiment changes. BMP58x and everything else stay as they are.
KEYS = ("sgp41", "scd41", "scd41_interval_s", "tag_scan", "wifi_power_save")
BASE = {"sgp41": False, "scd41": "off", "scd41_interval_s": 300, "tag_scan": False, "wifi_power_save": "max"}
TESTS = {
    "SGP41": {"sgp41": True},
    "SCD_SS": {"scd41": "single_shot"},  # one shot every 5 minutes
    "SS60": {"scd41": "single_shot", "scd41_interval_s": 60},
    "SS15": {"scd41": "single_shot", "scd41_interval_s": 15},
    "SCD_LP": {"scd41": "low_power"},  # every 30 s
    "SCD_P": {"scd41": "periodic"},  # every 5 s
    "TAG": {"tag_scan": True},
    "PS_MIN": {"wifi_power_save": "min"},
    "PS_OFF": {"wifi_power_save": "off"},
    # Combinations, to see whether the effects add up.
    "DEFAULT": {"sgp41": True, "scd41": "single_shot", "wifi_power_save": "min"},  # the boards' usual settings
    "NEWDEF": {"sgp41": True, "scd41": "low_power", "wifi_power_save": "min"},
    "FULL": {"sgp41": True, "scd41": "periodic", "wifi_power_save": "min", "tag_scan": True},
}
CYCLE = ["SCD_P", "PS_MIN", "TAG", "SCD_SS", "FULL", "SGP41", "PS_OFF", "NEWDEF", "SCD_LP", "DEFAULT", "SS15", "SS60"]


def stamp(t: float) -> str:
    return dt.datetime.fromtimestamp(t).isoformat(timespec="seconds")


def append(path: Path, record: dict) -> None:
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


# The logs go into the public repository: leave out the Bluetooth tag sightings (they show when
# someone's tags were in the room), the board's log lines and the network details.
SKIPPED_TOPICS = ("/ble", "/log")
PRIVATE_FIELDS = ("previous_log", "wifi_ssid", "mqtt_host", "mqtt_user")


def public(topic: str, payload):
    """The message as it may be stored, or None to leave it out."""
    if topic.endswith(SKIPPED_TOPICS):
        return None
    if isinstance(payload, dict):
        payload = {k: v for k, v in payload.items() if k not in PRIVATE_FIELDS}
    return payload


class Logger(threading.Thread):
    """Writes the board's messages to log.jsonl (see public()); reconnects after a broker failure."""

    def __init__(self, broker, topic: str, path: Path):
        super().__init__(daemon=True)
        self.broker, self.topic, self.path = broker, topic, path

    def run(self) -> None:
        while True:
            try:
                c = MqttClient(self.broker.host, self.broker.port, self.broker.user, self.broker.password)
                c.subscribe(self.topic + "/#")
                while True:
                    for m in c.poll(5):
                        text = m.payload.decode("utf-8", "replace")
                        try:
                            payload = json.loads(text)
                        except ValueError:
                            payload = text
                        payload = public(m.topic, payload)
                        if payload is None:
                            continue
                        now = time.time()
                        append(self.path, {"rx": now, "rx_iso": stamp(now), "topic": m.topic,
                                           "retained": m.retained, "payload": payload})
            except (MqttError, OSError) as e:
                print(f"{stamp(time.time())} logger: {e}, reconnecting", flush=True)
                time.sleep(5)


def client(broker) -> MqttClient:
    return MqttClient(broker.host, broker.port, broker.user, broker.password)


def read_config(broker, topic: str) -> dict:
    c = client(broker)
    c.subscribe(topic + "/config")
    try:
        for m in c.poll(10):
            if m.topic == topic + "/config":
                return json.loads(m.payload)
    finally:
        c.close()
    sys.exit(f"No retained {topic}/config: is the device ID right?")


def send(broker, topic: str, label: str, cfg: dict, events: Path) -> None:
    """Sends the settings until the board answers applied or unchanged (it refuses during a firmware trial)."""
    while True:
        try:
            c = client(broker)
            c.subscribe(topic + "/config/result")
            t0 = time.time()
            c.publish(topic + "/set/config", json.dumps(cfg))
            result = None
            for m in c.poll(15):
                if m.topic.endswith("/config/result") and not m.retained:
                    result = json.loads(m.payload)
            c.close()
            append(events, {"t": t0, "iso": stamp(t0), "label": label, "cfg": cfg, "result": result})
            answer = result.get("result") if isinstance(result, dict) else None
            print(f"{stamp(t0)} {label}: {answer or 'no answer'}", flush=True)
            if answer in ("applied", "unchanged"):
                return
        except (MqttError, OSError, ValueError) as e:
            print(f"{stamp(time.time())} {label}: {e}", flush=True)
        time.sleep(60)


def keep_awake(on: bool) -> None:
    if os.name == "nt":
        import ctypes
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if on else 0))


def sequence(args) -> list[str]:
    if args.sequence:
        tests = [s for s in args.sequence.split(",") if s and s != "BASE"]
        bad = [s for s in tests if s not in TESTS]
        if bad:
            sys.exit(f"Unknown test(s) {', '.join(bad)}; known: {', '.join(TESTS)}")
    else:
        tests = []
        for r in range(args.repeat):  # each repeat in another order, so a test has other neighbours
            k = (5 * r) % len(CYCLE)
            tests += CYCLE[k:] + CYCLE[:k]
    labels = ["BASE"]
    for t in tests:
        labels += [t, "BASE"]
    return labels


def run(args) -> int:
    broker = broker_from(args)
    topic = f"{broker.base}/{args.device}"
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    original_file = out / "original-config.json"
    if not original_file.exists():
        cfg = read_config(broker, topic)
        original_file.write_text(json.dumps({k: cfg[k] for k in KEYS if k in cfg}, indent=1) + "\n")
    original = json.loads(original_file.read_text())
    labels = sequence(args)
    hours = len(labels) * args.dwell / 60
    print(f"{len(labels)} segments of {args.dwell:g} min, about {hours:.1f} h; afterwards back to {original}")
    Logger(broker, topic, out / "log.jsonl").start()
    keep_awake(True)
    try:
        for label in labels:
            cfg = dict(BASE)
            cfg.update(TESTS.get(label, {}))
            send(broker, topic, label, cfg, out / "events.jsonl")
            time.sleep(args.dwell * 60)
    except KeyboardInterrupt:
        print("interrupted")
    finally:
        send(broker, topic, "RESTORE", original, out / "events.jsonl")
        keep_awake(False)
    return 0


def restore(args) -> int:
    broker = broker_from(args)
    out = Path(args.out)
    original = json.loads((out / "original-config.json").read_text())
    send(broker, f"{broker.base}/{args.device}", "RESTORE", original, out / "events.jsonl")
    return 0


# --- analysis -------------------------------------------------------------------------------


def when(text: str) -> float:
    try:
        return float(text)
    except ValueError:
        return dt.datetime.fromisoformat(text).timestamp()


def load(d: Path):
    events = [json.loads(l) for l in (d / "events.jsonl").open(encoding="utf-8")]
    # A switch the board did not take is no segment border.
    events = [e for e in events if isinstance(e.get("result"), dict)
              and e["result"].get("result") in ("applied", "unchanged")]
    states = []
    for line in (d / "log.jsonl").open(encoding="utf-8"):
        m = json.loads(line)
        if m["topic"].endswith("/state") and isinstance(m["payload"], dict):
            p = m["payload"]
            if "bmp580_temperature_c" in p:  # the field's name until 2026-12-08 (the logs of 2026-12)
                p.setdefault("bmp58x_temperature_c", p["bmp580_temperature_c"])
            states.append((m["rx"], p))
    exclude = []
    if (d / "exclude.txt").exists():
        for line in (d / "exclude.txt").open(encoding="utf-8"):
            parts = line.split()
            if len(parts) >= 2 and not line.startswith("#"):
                exclude.append((when(parts[0]), when(parts[1])))
    return events, states, exclude


FIELDS = {"sht": "temperature_c", "rh": "humidity_pct", "scd": "scd41_temperature_c",
          "bmp": "bmp58x_temperature_c", "chip": "chip_temperature_c"}


def analyse(args) -> int:
    d = Path(args.dir)
    events, states, exclude = load(d)
    last = states[-1][0] if states else 0
    segs = []
    for i, e in enumerate(events):
        end = events[i + 1]["t"] if i + 1 < len(events) else last
        segs.append((e["t"], end, e["label"]))

    def settled(a: float, b: float) -> dict:
        lo, hi = max(b - args.window * 60, a + 10 * 60), b - 20
        out = {}
        for k, f in FIELDS.items():
            v = [p[f] for t, p in states if lo <= t < hi and isinstance(p.get(f), (int, float))
                 and not any(x0 <= t < x1 for x0, x1 in exclude)]
            out[k] = statistics.fmean(v) if len(v) > 3 else None
        return out

    means = [settled(a, b) for a, b, _ in segs]
    rows = []
    for i, (a, b, label) in enumerate(segs):
        if label in ("BASE", "RESTORE") or i == 0 or i + 1 >= len(segs):
            continue
        if segs[i - 1][2] != "BASE" or segs[i + 1][2] != "BASE":
            continue
        x, b0, b1 = means[i], means[i - 1], means[i + 1]
        r = {"label": label, "start": stamp(a)}
        for k in FIELDS:
            ok = None not in (x[k], b0[k], b1[k])
            r["d_" + k] = x[k] - (b0[k] + b1[k]) / 2 if ok else None
        r["drift_sht"] = b1["sht"] - b0["sht"] if None not in (b0["sht"], b1["sht"]) else None
        for k in ("scd", "bmp", "chip"):
            r[k + "_minus_sht"] = x[k] - x["sht"] if None not in (x[k], x["sht"]) else None
        rows.append(r)

    def f(v, w=7, p=3):
        return f"{v:+{w}.{p}f}" if v is not None else " " * (w - 1) + "-"

    print(f"Each test minus the BASE around it; last {args.window:g} min of each segment.")
    print(f"{'test':8} {'start':19} {'SHT45':>7} {'RH %':>6} {'chip':>6} {'drift':>7} {'SCD-SHT':>7} {'BMP-SHT':>7}")
    for r in rows:
        print(f"{r['label']:8} {r['start']:19} {f(r['d_sht'])} {f(r['d_rh'], 6, 2)} {f(r['d_chip'], 6, 2)} "
              f"{f(r['drift_sht'])} {f(r['scd_minus_sht'], 7, 2)} {f(r['bmp_minus_sht'], 7, 2)}")
    print("\nPer test (SHT45, °C): mean, and each run")
    for label in TESTS:
        v = [r["d_sht"] for r in rows if r["label"] == label and r["d_sht"] is not None]
        if v:
            print(f"{label:8} {statistics.fmean(v):+.3f}   " + " ".join(f"{x:+.3f}" for x in v))
    (d / "deltas.json").write_text(json.dumps(rows, indent=1) + "\n")
    return 0


def plot(args) -> int:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = Path(args.dir)
    events, states, exclude = load(d)
    states = [s for s in states if s[0] >= events[0]["t"] - 1800]
    T = [dt.datetime.fromtimestamp(t) for t, _ in states]

    def col(f):
        return [p.get(f) if isinstance(p.get(f), (int, float)) else float("nan") for _, p in states]

    fig, ax = plt.subplots(3, 1, figsize=(18, 11), sharex=True)
    ax[0].plot(T, col("temperature_c"), ".", ms=2, label="SHT45")
    ax[0].plot(T, col("scd41_temperature_c"), ".", ms=2, label="SCD41")
    ax[0].plot(T, col("bmp58x_temperature_c"), ".", ms=2, label="BMP58x")
    ax[1].plot(T, col("chip_temperature_c"), ".", ms=2, label="chip", color="g")
    ax[2].plot(T, col("humidity_pct"), ".", ms=2, label="RH SHT45")
    for i, e in enumerate(events):
        x0 = dt.datetime.fromtimestamp(e["t"])
        if e["label"] not in ("BASE", "RESTORE"):
            x1 = dt.datetime.fromtimestamp(events[i + 1]["t"]) if i + 1 < len(events) else T[-1]
            for a in ax:
                a.axvspan(x0, x1, color="orange", alpha=0.12)
            ax[0].annotate(e["label"], (x0, 1), xycoords=("data", "axes fraction"), fontsize=8, va="top")
    for x0, x1 in exclude:
        for a in ax:
            a.axvspan(dt.datetime.fromtimestamp(x0), dt.datetime.fromtimestamp(x1), color="grey", alpha=0.3)
    for a in ax:
        a.legend(markerscale=5, loc="lower left")
        a.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(args.png, dpi=75)
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("run", "restore"):
        s = sub.add_parser(name)
        s.add_argument("--device", required=True, help="device ID, such as climasense-2d5f44")
        s.add_argument("--out", required=True, help="folder for the log, the switches and the original settings")
        s.add_argument("--host")
        s.add_argument("--port", type=int)
        s.add_argument("--user")
        s.add_argument("--base")
    s = sub.choices["run"]
    s.add_argument("--repeat", type=int, default=1, help=f"cycles of all {len(CYCLE)} tests (12.5 h each at 30 min)")
    s.add_argument("--dwell", type=float, default=30, help="minutes per segment")
    s.add_argument("--sequence", help="tests to run instead of the cycle, comma-separated: " + ",".join(TESTS))
    s = sub.add_parser("analyse")
    s.add_argument("dir")
    s.add_argument("--window", type=float, default=12)
    s = sub.add_parser("plot")
    s.add_argument("dir")
    s.add_argument("png")
    args = p.parse_args()
    return {"run": run, "restore": restore, "analyse": analyse, "plot": plot}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
