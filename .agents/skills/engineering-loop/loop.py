"""Single-writer engineering queue. Only the separate pre-order review can issue a verdict."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

SKILLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILLS / "review-fix"))
sys.path.insert(0, str(SKILLS / "preorder-check"))
from hold_queue import select
from resolve_main import resolve_main

LIMIT = 3
STAGES = {"manufacture", "power", "commissioning"}
WAIT = {"owner", "external", "dead-end", "incomplete"}
RESULTS = WAIT | {"ready", "cleared"}


def add(state, ids, note):
    if not ids or any(not key.strip() for key in ids):
        raise ValueError("Supply nonempty IDs")
    used = {key for item in state["work"] for key in item["ids"]}
    if len(set(ids)) != len(ids) or used.intersection(ids):
        raise ValueError("Duplicate ID. Reopen its existing cause instead.")
    state["work"].append(dict(ids=ids, rounds=0, status="ready", history=[note]))


def initial(report, groups, main):
    ids = select(report, [])
    state = dict(start=main, report=str(report.resolve()), work=[])
    for group in groups:
        if set(group) - set(ids):
            raise ValueError("Group outside report holds")
        add(state, group, "Reconcile related holds")
    grouped = {key for group in groups for key in group}
    for key in ids:
        if key not in grouped:
            add(state, [key], "Reconcile hold")
    return state


def needs_assessment(item):
    a = item.get("assessment")
    return item["status"] == "external" and (
        not a or (a["stage"] == "manufacture" and not a.get("designs"))
    )


def reassess(state):
    """Return legacy external decisions to the lead without spending fix rounds."""
    for item in state["work"]:
        if needs_assessment(item):
            # Earlier assessments remain in the append-only assessments list.
            item.pop("assessment", None)
            item["status"] = "ready"
            item["history"].append("external -> ready: check stage and design alternatives")


def transition(state, key, action, note, assessment=None):
    item = next((w for w in state["work"] if key in w["ids"]), None)
    if not item or not note.strip():
        raise ValueError("Existing ID and evidence or action required")
    old = item["status"]
    if action == "external":
        if not assessment or assessment.get("stage") not in STAGES or not all(
            assessment.get(k, "").strip() for k in ("methods", "alternative", "delay", "review")
        ):
            raise ValueError("External requires stage, methods, alternative, delay and independent review")
        report = Path(assessment["review"]).resolve()
        if assessment["stage"] == "manufacture":
            designs = Path(assessment.get("designs", "")).resolve()
            if not designs.is_file() or not designs.read_bytes().strip():
                raise ValueError("Manufacture requires --designs with an engineering comparison")
            digest = hashlib.sha256(designs.read_bytes()).hexdigest()
            if report.is_file() and digest == hashlib.sha256(report.read_bytes()).hexdigest():
                raise ValueError("Independent review and engineering comparison must be distinct")
            assessment["designs"] = str(designs)
            assessment["designs_sha256"] = digest
        elif "designs" in assessment:
            raise ValueError("--designs is for manufacturing dependencies only")
        if not report.is_file() or not report.read_bytes().strip():
            raise ValueError("Missing independent review evidence")
        assessment["review"] = str(report)
        assessment["sha256"] = hashlib.sha256(report.read_bytes()).hexdigest()
    elif assessment:
        raise ValueError("Assessment flags apply only to external work")
    if action == "begin":
        if old != "ready" or item["rounds"] >= LIMIT:
            raise ValueError("No eligible correction round")
        item["rounds"] += 1
        item["status"] = "verify"
    elif action == "reopen":
        if old not in WAIT | {"cleared", "exhausted"}:
            raise ValueError("Finish pending work before reopening")
        item["status"] = "ready"
    elif action in RESULTS:
        if old not in {"ready", "verify"}:
            raise ValueError("Reopen with new evidence first")
        item["status"] = "exhausted" if action == "ready" and item["rounds"] >= LIMIT else action
    else:
        raise ValueError("Unknown transition")
    if action == "external":
        item.setdefault("assessments", []).append(assessment)
        item["assessment"] = assessment
    else:
        item.pop("assessment", None)
    item["history"].append(f"{old} -> {item['status']}: {note}")


def next_step(state):
    statuses = {w["status"] for w in state["work"]}
    if "verify" in statuses:
        return "Finish in-flight verification"
    if "ready" in statuses:
        return "Continue engineering"
    for item in state["work"]:
        if item["status"] != "external":
            continue
        a = item.get("assessment")
        if needs_assessment(item):
            return "Run reassess for legacy external holds"
        if a["stage"] == "manufacture":
            designs = Path(a["designs"])
            if not designs.is_file() or hashlib.sha256(designs.read_bytes()).hexdigest() != a["designs_sha256"]:
                return "Reopen missing or changed engineering comparison for " + ",".join(item["ids"])
        report = Path(a["review"])
        if not report.is_file() or hashlib.sha256(report.read_bytes()).hexdigest() != a["sha256"]:
            return "Reopen missing or changed independent evidence for " + ",".join(item["ids"])
    if statuses - {"cleared", "external"} or any(
        w["status"] == "external" and w["assessment"]["stage"] == "manufacture"
        for w in state["work"]
    ):
        return "Reassess blockers and dependencies"
    return "Check eligibility for full pre-order review"


def save(path, state):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def main():
    sys.stdout.reconfigure(errors="backslashreplace")
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    init = sub.add_parser("init")
    init.add_argument("report", type=Path)
    init.add_argument("--group", nargs="+", action="append", default=[])
    sub.add_parser("status")
    sub.add_parser("reassess")
    extra = sub.add_parser("add")
    extra.add_argument("ids", nargs="+")
    extra.add_argument("--note", required=True)
    update = sub.add_parser("set")
    update.add_argument("id")
    update.add_argument("action", choices=sorted(RESULTS | {"begin", "reopen"}))
    update.add_argument("note")
    update.add_argument("--stage", choices=sorted(STAGES))
    for field in ("methods", "alternative", "delay", "review", "designs"):
        update.add_argument("--" + field)
    a = p.parse_args()
    try:
        candidate = resolve_main()
        root = Path(candidate["root"])
        if not Path.cwd().samefile(root) or not (root / ".agents/skills").samefile(SKILLS):
            raise ValueError("Run from verified local main using its helper")
        folder = root.parent / "climasense-engineering-rev-2.0"
        path = folder / "queue.json"
        if a.cmd == "init":
            state = initial(a.report, a.group, candidate)
            folder.mkdir(exist_ok=True)
            if path.exists():
                raise ValueError("Existing queue. Resume with status.")
            save(path, state)
        else:
            state = json.loads(path.read_text(encoding="utf-8"))
            if state["start"]["root"] != str(root):
                raise ValueError("Run root changed")
            if a.cmd == "add":
                if not a.note.strip():
                    raise ValueError("Evidence required")
                add(state, a.ids, a.note)
            elif a.cmd == "reassess":
                reassess(state)
            elif a.cmd == "set":
                fields = ("stage", "methods", "alternative", "delay", "review", "designs")
                assessment = {k: getattr(a, k) for k in fields if getattr(a, k) is not None}
                transition(state, a.id, a.action, a.note, assessment)
            if a.cmd != "status":
                save(path, state)
        print(path, "current main", candidate["sha"])
        for item in state["work"]:
            print(",".join(item["ids"]), item["status"], item["rounds"],
                  item.get("assessment", {}).get("stage", ""), item["history"][-1])
        print(next_step(state))
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        p.exit(2, f"Queue error: {error}\n")


if __name__ == "__main__":
    main()
