"""Single-writer engineering queue. Only the separate pre-order review can issue a verdict."""

import argparse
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


def transition(state, key, action, note):
    item = next((w for w in state["work"] if key in w["ids"]), None)
    if not item or not note.strip():
        raise ValueError("Existing ID and evidence or action required")
    old = item["status"]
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
    item["history"].append(f"{old} -> {item['status']}: {note}")


def next_step(state):
    statuses = {w["status"] for w in state["work"]}
    if "verify" in statuses:
        return "Finish in-flight verification"
    if "ready" in statuses:
        return "Continue engineering"
    if statuses - {"cleared"}:
        return "Reassess blockers and dependencies"
    return "Check eligibility for full pre-order review"


def save(path, state):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    init = sub.add_parser("init")
    init.add_argument("report", type=Path)
    init.add_argument("--group", nargs="+", action="append", default=[])
    sub.add_parser("status")
    extra = sub.add_parser("add")
    extra.add_argument("ids", nargs="+")
    extra.add_argument("--note", required=True)
    update = sub.add_parser("set")
    update.add_argument("id")
    update.add_argument("action", choices=sorted(RESULTS | {"begin", "reopen"}))
    update.add_argument("note")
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
            elif a.cmd == "set":
                transition(state, a.id, a.action, a.note)
            if a.cmd != "status":
                save(path, state)
        print(path, "current main", candidate["sha"])
        for item in state["work"]:
            print(",".join(item["ids"]), item["status"], item["rounds"], item["history"][-1])
        print(next_step(state))
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        p.exit(2, f"Queue error: {error}\n")


if __name__ == "__main__":
    main()
