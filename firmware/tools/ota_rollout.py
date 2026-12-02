#!/usr/bin/env python3
"""Roll a signed release out to the ClimaSense devices on the MQTT broker, by hand.

Releases reach the boards through the homelab service climasense-ota by themselves; this script is
for looking at the devices and for test rollouts, or for when the service is not running.

    python firmware/tools/ota_rollout.py devices
    python firmware/tools/ota_rollout.py wait-release 0.9.0
    python firmware/tools/ota_rollout.py push 0.9.0 [--device ID ...] [--one-at-a-time] [--force] [--yes]

`devices` lists every device the broker knows from its retained status and boot report: online or
offline, firmware, on trial. `wait-release` waits until the Release workflow has published
climasense-<version>.bin on GitHub and checks the version inside the image. `push` does that check,
sends the release's URL to every online device that runs an older release (or the ones named with
--device), and follows each one through download, restart, trial and confirmation, or the failure.
The command is not retained, as before; a retained one on the same topic stays as it is. It asks
before sending unless --yes is given. Process: firmware/README.md, "Rolling out a release".

The broker comes from --host/--port/--user/--base, or the environment (CLIMASENSE_MQTT_HOST,
CLIMASENSE_MQTT_PORT, CLIMASENSE_MQTT_USER, CLIMASENSE_MQTT_PASSWORD, CLIMASENSE_MQTT_BASE), or
broker.ini next to this script (git-ignored; template broker.ini.example). It is not part of the
firmware build: the boards get their broker in the setup portal. The password is never printed and
is not taken on the command line, where it would land in the shell history.

Only Python's standard library: a minimal MQTT 3.1.1 client (QoS 0 and 1) is part of this file.
"""

from __future__ import annotations

import argparse
import configparser
import json
import os
import re
import socket
import struct
import sys
import time
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass
from pathlib import Path

DEFAULT_REPO = "Norman0406/ClimaSense"
BROKER_FILE = Path(__file__).resolve().parent / "broker.ini"

# The device keeps new firmware once it has been connected for 3 minutes and gives up after 10
# (firmware/README.md, "Installing a release"); with the download on top, 15 minutes is enough.
DEFAULT_TIMEOUT_S = 15 * 60
COLLECT_S = 3.0  # how long retained messages are gathered after subscribing
VERSION_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")


# --- a minimal MQTT 3.1.1 client --------------------------------------------------------------


class MqttError(Exception):
    pass


@dataclass
class Message:
    topic: str
    payload: bytes
    retained: bool


def _encode_length(n: int) -> bytes:
    out = bytearray()
    while True:
        byte = n % 128
        n //= 128
        out.append(byte | 0x80 if n else byte)
        if not n:
            return bytes(out)


def _string(text: str) -> bytes:
    data = text.encode("utf-8")
    return struct.pack("!H", len(data)) + data


class MqttClient:
    KEEPALIVE_S = 60

    def __init__(self, host: str, port: int, user: str | None, password: str | None):
        self._sock = socket.create_connection((host, port), timeout=10)
        self._buffer = bytearray()
        self._next_id = 1
        self._acked: set[int] = set()
        self._inbox: list[Message] = []
        flags = 0x02  # clean session: nothing is kept for this client on the broker
        payload = _string(f"climasense-rollout-{uuid.uuid4().hex[:8]}")
        if user:
            flags |= 0x80
            payload += _string(user)
            if password:
                flags |= 0x40
                payload += _string(password)
        variable = _string("MQTT") + bytes([4, flags]) + struct.pack("!H", self.KEEPALIVE_S)
        self._send(0x10, variable + payload)
        kind, body = self._read_packet(deadline=time.monotonic() + 10)
        if kind != 0x20 or len(body) != 2:
            raise MqttError("the broker did not answer the connection request")
        if body[1] != 0:
            reasons = {1: "protocol version refused", 2: "client ID refused", 3: "broker unavailable",
                       4: "wrong user name or password", 5: "not authorised"}
            raise MqttError(f"connection refused: {reasons.get(body[1], body[1])}")
        self._last_sent = time.monotonic()

    def _send(self, header: int, body: bytes) -> None:
        self._sock.sendall(bytes([header]) + _encode_length(len(body)) + body)
        self._last_sent = time.monotonic()

    def _packet_id(self) -> int:
        pid = self._next_id
        self._next_id = pid % 65535 + 1
        return pid

    def _read_packet(self, deadline: float) -> tuple[int, bytes] | None:
        """The next complete packet, or None once the deadline has passed."""
        while True:
            parsed = self._take_packet()
            if parsed is not None:
                return parsed
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return None
            self._sock.settimeout(min(remaining, 1.0))
            try:
                data = self._sock.recv(4096)
            except socket.timeout:
                continue
            if not data:
                raise MqttError("the broker closed the connection")
            self._buffer += data

    def _take_packet(self) -> tuple[int, bytes] | None:
        if len(self._buffer) < 2:
            return None
        length, multiplier, i = 0, 1, 1
        while True:
            if i >= len(self._buffer):
                return None
            byte = self._buffer[i]
            length += (byte & 0x7F) * multiplier
            multiplier *= 128
            i += 1
            if not byte & 0x80:
                break
            if i > 4:
                raise MqttError("malformed packet from the broker")
        if len(self._buffer) < i + length:
            return None
        header = self._buffer[0]
        body = bytes(self._buffer[i:i + length])
        del self._buffer[:i + length]
        return header, body

    def _handle(self, header: int, body: bytes) -> None:
        kind = header & 0xF0
        if kind == 0x30:  # PUBLISH
            qos = (header >> 1) & 0x03
            (topic_len,) = struct.unpack("!H", body[:2])
            topic = body[2:2 + topic_len].decode("utf-8", "replace")
            rest = body[2 + topic_len:]
            if qos:
                (pid,) = struct.unpack("!H", rest[:2])
                rest = rest[2:]
                self._send(0x40, struct.pack("!H", pid))  # PUBACK (only QoS 0 and 1 are subscribed)
            self._inbox.append(Message(topic, rest, bool(header & 0x01)))
        elif kind in (0x40, 0x90):  # PUBACK, SUBACK
            (pid,) = struct.unpack("!H", body[:2])
            if kind == 0x90 and len(body) > 2 and body[2] == 0x80:
                raise MqttError("the broker refused a subscription (check the user's ACL)")
            self._acked.add(pid)
        # PINGRESP and anything else: nothing to do

    def _wait_ack(self, pid: int, what: str) -> None:
        deadline = time.monotonic() + 10
        while pid not in self._acked:
            packet = self._read_packet(deadline)
            if packet is None:
                raise MqttError(f"no acknowledgement for {what}")
            self._handle(*packet)
        self._acked.discard(pid)

    def subscribe(self, topic: str) -> None:
        pid = self._packet_id()
        self._send(0x82, struct.pack("!H", pid) + _string(topic) + bytes([1]))
        self._wait_ack(pid, f"the subscription to {topic}")

    def publish(self, topic: str, payload: str) -> None:
        """QoS 1, not retained, as before: a push is a one-off command and leaves a retained command
        on the topic (the firmware a device should run, kept by the homelab service) as it is. A
        device also follows "force" only from a command it gets live."""
        pid = self._packet_id()
        self._send(0x32, _string(topic) + struct.pack("!H", pid) + payload.encode("utf-8"))
        self._wait_ack(pid, f"the message to {topic}")

    def poll(self, seconds: float) -> list[Message]:
        """Messages that arrive within `seconds` (and any that arrived before)."""
        deadline = time.monotonic() + seconds
        while True:
            if time.monotonic() - self._last_sent > self.KEEPALIVE_S / 2:
                self._send(0xC0, b"")  # PINGREQ
            packet = self._read_packet(min(deadline, time.monotonic() + 1.0))
            if packet is not None:
                self._handle(*packet)
            elif time.monotonic() >= deadline:
                break
        out, self._inbox = self._inbox, []
        return out

    def close(self) -> None:
        try:
            self._send(0xE0, b"")  # DISCONNECT
        except OSError:
            pass
        self._sock.close()


# --- broker settings ------------------------------------------------------------------------


@dataclass
class Broker:
    host: str
    port: int
    user: str | None
    password: str | None
    base: str


def _broker_file() -> dict[str, str]:
    """The [broker] section of broker.ini next to this script, if there is one."""
    if not BROKER_FILE.exists():
        return {}
    parser = configparser.ConfigParser(interpolation=None)  # a '%' in a password stays as it is
    try:
        parser.read(BROKER_FILE, encoding="utf-8")
    except configparser.Error as e:
        sys.exit(f"{BROKER_FILE} cannot be read: {e}")
    if not parser.has_section("broker"):
        sys.exit(f"{BROKER_FILE} has no [broker] section (see broker.ini.example).")
    return {k: v.strip() for k, v in parser["broker"].items()}


def broker_from(args: argparse.Namespace) -> Broker:
    file = _broker_file()

    def pick(arg: str | None, env: str, key: str, default: str | None = None) -> str | None:
        return arg or os.environ.get(env) or file.get(key) or default

    host = pick(args.host, "CLIMASENSE_MQTT_HOST", "host")
    if not host:
        sys.exit(f"No broker: copy broker.ini.example (mqtt.lan) to {BROKER_FILE}, "
                 "or set CLIMASENSE_MQTT_HOST, or give --host.")
    port = pick(str(args.port) if args.port else None, "CLIMASENSE_MQTT_PORT", "port", "1883")
    user = pick(args.user, "CLIMASENSE_MQTT_USER", "user")
    password = pick(None, "CLIMASENSE_MQTT_PASSWORD", "password")
    base = pick(args.base, "CLIMASENSE_MQTT_BASE", "base", "climasense")
    try:
        port_number = int(port)
    except ValueError:
        sys.exit(f"The broker port must be a number, not {port!r}.")
    return Broker(host, port_number, user or None, password or None, base)


def connect(broker: Broker) -> MqttClient:
    login = f" as {broker.user}" if broker.user else " without login"
    print(f"Broker {broker.host}:{broker.port}{login}, base topic {broker.base}")
    try:
        return MqttClient(broker.host, broker.port, broker.user, broker.password)
    except (OSError, MqttError) as e:
        sys.exit(f"Cannot connect to the broker: {e}")


# --- devices --------------------------------------------------------------------------------


@dataclass
class Device:
    id: str
    status: str = "?"
    firmware: str = "?"
    name: str = ""
    on_trial: bool = False

    @property
    def release(self) -> tuple[int, int, int] | None:
        """The X.Y.Z of a release build ("0.8.0+1a2b3c4"); None for a local build ("main-1a2b3c4")."""
        return parse_version(self.firmware.split("+", 1)[0])


def parse_version(text: str) -> tuple[int, int, int] | None:
    m = VERSION_RE.match(text)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def topic_parts(base: str, topic: str) -> tuple[str, str] | None:
    """(device ID, rest) for <base>/<id>/<rest>."""
    prefix = base + "/"
    if not topic.startswith(prefix):
        return None
    parts = topic[len(prefix):].split("/", 1)
    return (parts[0], parts[1]) if len(parts) == 2 else None


def json_of(payload: bytes) -> dict:
    try:
        value = json.loads(payload.decode("utf-8"))
        return value if isinstance(value, dict) else {}
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {}


def gather_devices(client: MqttClient, base: str) -> dict[str, Device]:
    client.subscribe(f"{base}/+/status")
    client.subscribe(f"{base}/+/boot")
    devices: dict[str, Device] = {}
    for msg in client.poll(COLLECT_S):
        parts = topic_parts(base, msg.topic)
        if parts is None:
            continue
        dev = devices.setdefault(parts[0], Device(parts[0]))
        if parts[1] == "status":
            dev.status = msg.payload.decode("utf-8", "replace")
        elif parts[1] == "boot":
            boot = json_of(msg.payload)
            dev.firmware = str(boot.get("firmware", "?"))
            dev.name = str(boot.get("name", ""))
            dev.on_trial = bool(boot.get("on_trial", False))
    return devices


def print_devices(devices: dict[str, Device]) -> None:
    if not devices:
        print("No devices on this broker (no retained status or boot report under the base topic).")
        return
    print(f"{'device':24} {'status':8} {'firmware':22} name")
    for dev in sorted(devices.values(), key=lambda d: d.id):
        firmware = dev.firmware + (" (on trial)" if dev.on_trial else "")
        print(f"{dev.id:24} {dev.status:8} {firmware:22} {dev.name}")


# --- the release on GitHub ------------------------------------------------------------------


def _http_get(url: str, headers: dict[str, str] | None = None, limit: int | None = None) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "climasense-ota-rollout", **(headers or {})})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read(limit) if limit else response.read()


def image_url(repo: str, version: str) -> str:
    return f"https://github.com/{repo}/releases/download/v{version}/climasense-{version}.bin"


def check_release(repo: str, version: str) -> str | None:
    """None when the release is complete and its image carries the version, else what is missing."""
    try:
        release = json.loads(_http_get(f"https://api.github.com/repos/{repo}/releases/tags/v{version}"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return f"no release v{version} yet"
        return f"GitHub answered {e.code} ({e.reason})"
    except urllib.error.URLError as e:
        return f"GitHub not reachable ({e.reason})"
    assets = {a.get("name") for a in release.get("assets", [])}
    if f"climasense-{version}.bin" not in assets:
        return f"release v{version} has no climasense-{version}.bin yet"
    # The version inside the image: bytes 48..79 of the app description (as the workflow checks).
    try:
        head = _http_get(image_url(repo, version), headers={"Range": "bytes=0-79"}, limit=80)
    except urllib.error.URLError as e:
        return f"the image cannot be downloaded ({e})"
    if len(head) < 80 or head[0] != 0xE9:
        return "the release's .bin is not a firmware image"
    inside = head[48:80].split(b"\0", 1)[0].decode("ascii", "replace")
    if not inside.startswith(f"{version}+"):
        return f"the image says version {inside!r}, expected {version}+<commit>"
    return None


def wait_release(repo: str, version: str, timeout_s: float) -> bool:
    deadline = time.monotonic() + timeout_s
    last = None
    while True:
        problem = check_release(repo, version)
        if problem is None:
            print(f"Release v{version} is published: {image_url(repo, version)}")
            return True
        if problem != last:
            print(f"Waiting: {problem}")
            last = problem
        if time.monotonic() >= deadline:
            print(f"Gave up after {timeout_s / 60:.0f} minutes. Check the run under "
                  f"https://github.com/{repo}/actions/workflows/release.yml")
            return False
        time.sleep(30)


# --- the rollout ----------------------------------------------------------------------------


@dataclass
class Progress:
    device: Device
    phase: str = "sent"
    restarted: bool = False
    detail: str = ""
    done: bool = False
    ok: bool = False
    shown_pct: int = -1


def follow(client: MqttClient, base: str, target: str, progress: dict[str, Progress], timeout_s: float) -> None:
    """Follows the devices in `progress` until each is confirmed, has failed, or time runs out."""
    deadline = time.monotonic() + timeout_s
    while not all(p.done for p in progress.values()):
        if time.monotonic() >= deadline:
            for p in progress.values():
                if not p.done:
                    p.done, p.detail = True, f"timed out in phase '{p.phase}'"
                    print(f"  {p.device.id}: {p.detail}")
            return
        for msg in client.poll(2.0):
            parts = topic_parts(base, msg.topic)
            if parts is None or msg.retained or parts[0] not in progress:
                continue  # retained copies are from before the update
            p = progress[parts[0]]
            if p.done:
                continue
            if parts[1] == "ota":
                status = json_of(msg.payload)
                state = str(status.get("state", "?"))
                detail = str(status.get("detail", ""))
                # A retained command on the device's topic comes again whenever it reconnects; its
                # answers are not about this push. After the restart only the confirmation counts
                # (a retained command is refused on trial), and before it a refusal because an
                # update is running means ours is.
                if p.restarted and state != "confirmed":
                    continue
                if state == "refused" and detail == "an update is already running":
                    continue
                if state == "downloading" and isinstance(status.get("progress"), int):
                    step = status["progress"] // 25 * 25  # a line every quarter, not every message
                    if step > p.shown_pct:
                        print(f"  {p.device.id}: downloading {step} %" + (f" ({detail})" if detail else ""))
                        p.shown_pct = step
                    p.phase = state
                    continue
                if state != p.phase:
                    print(f"  {p.device.id}: {state}" + (f" ({detail})" if detail else ""))
                p.phase = state
                if state == "restarting":
                    p.restarted = True
                elif state in ("failed", "refused"):
                    p.done, p.detail = True, f"{state}: {detail}"
                elif state == "current":  # from 0.11.0: it runs that version already
                    p.done, p.ok = True, detail == target or detail.startswith(f"{target}+")
                    p.detail = f"runs {detail} already"
                elif state == "confirmed":
                    p.done, p.ok, p.detail = True, detail.startswith(f"{target}+"), detail
                    if not p.ok:
                        print(f"  {p.device.id}: confirmed a different version: {detail}")
            elif parts[1] == "boot":
                boot = json_of(msg.payload)
                firmware = str(boot.get("firmware", "?"))
                if firmware.startswith(f"{target}+"):
                    if boot.get("on_trial"):
                        p.phase = "on trial"
                        print(f"  {p.device.id}: running {firmware} on trial (kept after 3 minutes connected)")
                    else:
                        p.done, p.ok, p.detail = True, True, firmware
                        print(f"  {p.device.id}: confirmed {firmware}")
                elif p.restarted:
                    reason = boot.get("reset_reason", "?")
                    crash = " after a crash" if boot.get("crash") else ""
                    p.done, p.detail = True, f"rolled back to {firmware}{crash} (reset reason {reason})"
                    print(f"  {p.device.id}: {p.detail}")
            elif parts[1] == "status" and msg.payload == b"offline" and p.phase not in ("restarting", "on trial"):
                print(f"  {p.device.id}: went offline during '{p.phase}'")


def push(args: argparse.Namespace) -> int:
    version = args.version.lstrip("v")
    target = parse_version(version)
    if target is None:
        sys.exit(f"The version must be X.Y.Z, not {args.version!r}.")

    problem = check_release(args.repo, version)
    if problem:
        sys.exit(f"Not rolling out: {problem}. (wait-release {version} waits for the Release workflow.)")
    url = image_url(args.repo, version)
    print(f"Release v{version} checked: {url}")

    broker = broker_from(args)
    client = connect(broker)
    try:
        devices = gather_devices(client, broker.base)
        print_devices(devices)
        print()

        chosen: list[Device] = []
        for dev in sorted(devices.values(), key=lambda d: d.id):
            named = dev.id in args.device
            if args.device and not named:
                continue
            why = None
            if dev.status != "online":
                why = f"is {dev.status}"
            elif dev.on_trial:
                why = "is still on trial with its current firmware (it would refuse)"
            elif dev.release is None and not named:
                why = (f"runs a local build ({dev.firmware}): unsigned, it cannot check a release's signature "
                       "(from 0.11.0 it refuses at once); name it with --device to try anyway")
            elif dev.release is not None and dev.release >= target and not args.force:
                why = f"runs {dev.firmware} already" if dev.release == target else f"runs the newer {dev.firmware} (--force to go back)"
            if why:
                print(f"Skipping {dev.id}: {why}")
            else:
                chosen.append(dev)
        for missing in sorted(set(args.device) - devices.keys()):
            print(f"Skipping {missing}: not on this broker")

        if not chosen:
            print("Nothing to update.")
            return 0
        command = url + (" force" if args.force else "")
        print(f"\nWill send to {len(chosen)} device(s): {', '.join(d.id for d in chosen)}")
        print(f"  on {broker.base}/<id>/set/ota: {command}")
        if args.one_at_a_time:
            print("  one at a time, the next once the previous one has confirmed")
        if not args.yes:
            try:
                answer = input("Send? [y/N] ")
            except EOFError:  # no terminal to ask on: --yes is needed there
                answer = ""
            if answer.strip().lower() not in ("y", "yes"):
                print("Nothing sent.")
                return 1

        client.subscribe(f"{broker.base}/+/ota")
        groups = [[d] for d in chosen] if args.one_at_a_time else [chosen]
        results: dict[str, Progress] = {}
        for group in groups:
            progress = {d.id: Progress(d) for d in group}
            for dev in group:
                client.publish(f"{broker.base}/{dev.id}/set/ota", command)
                print(f"  {dev.id}: update sent")
            follow(client, broker.base, version, progress, args.timeout)
            results.update(progress)
            if args.one_at_a_time and not all(p.ok for p in progress.values()):
                print("Stopping: the last device did not confirm the update.")
                break

        print("\nResult:")
        for dev in chosen:
            p = results.get(dev.id)
            outcome = "not sent (stopped)" if p is None else ("updated, " if p.ok else "NOT updated: ") + p.detail
            print(f"  {dev.id:24} {outcome}")
        return 0 if all(p.ok for p in results.values()) and len(results) == len(chosen) else 2
    finally:
        client.close()


# --- command line ---------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--host", help="MQTT broker (else CLIMASENSE_MQTT_HOST or broker.ini)")
    parser.add_argument("--port", type=int, help="broker port (default 1883)")
    parser.add_argument("--user", help="MQTT user (the password only from CLIMASENSE_MQTT_PASSWORD)")
    parser.add_argument("--base", help="base topic (default climasense)")
    parser.add_argument("--repo", default=DEFAULT_REPO, help=f"GitHub repository (default {DEFAULT_REPO})")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("devices", help="list the devices on the broker")

    wait = sub.add_parser("wait-release", help="wait until the Release workflow has published a version")
    wait.add_argument("version", help="X.Y.Z")
    wait.add_argument("--timeout", type=float, default=30 * 60, help="seconds (default 1800)")

    p = sub.add_parser("push", help="send a release to the devices and follow the update")
    p.add_argument("version", help="X.Y.Z of a published release")
    p.add_argument("--device", action="append", default=[], help="only this device ID (repeatable)")
    p.add_argument("--one-at-a-time", action="store_true", help="next device only after the previous confirmed")
    p.add_argument("--force", action="store_true", help="also install over the same or a newer version")
    p.add_argument("--yes", action="store_true", help="send without asking")
    p.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_S,
                   help=f"seconds to follow each group (default {DEFAULT_TIMEOUT_S})")

    args = parser.parse_args()
    if args.command == "devices":
        broker = broker_from(args)
        client = connect(broker)
        try:
            print_devices(gather_devices(client, broker.base))
        finally:
            client.close()
        return 0
    if args.command == "wait-release":
        version = args.version.lstrip("v")
        if parse_version(version) is None:
            sys.exit(f"The version must be X.Y.Z, not {args.version!r}.")
        return 0 if wait_release(args.repo, version, args.timeout) else 1
    return push(args)


if __name__ == "__main__":
    sys.exit(main())
