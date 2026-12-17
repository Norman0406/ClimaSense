"""Create or audit a review-fix ledger. Never edit the source report or an existing ledger."""

import argparse
import csv
from collections import Counter
from pathlib import Path

ACTIONS = {"Hold design", "Check at order", "Test on prototype", "Defer", "Closed"}
FIELDS = ["ID", "cause", "disposition", "evidence", "next"]


def select(report, requested):
    rows = {}
    columns = None
    for line in report.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            columns = None
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if "ID" in cells and "Disposition" in cells:
            columns = cells
            continue
        if not columns or all(not c.strip("-:") for c in cells):
            continue
        if len(cells) != len(columns):
            raise ValueError(f"Malformed report row: {line}")
        key = cells[columns.index("ID")]
        action = cells[columns.index("Disposition")]
        if not key or key in rows or action not in ACTIONS:
            raise ValueError(f"Check report ID or disposition: {key} {action}")
        rows[key] = action
    if not rows:
        raise ValueError("No disposition table found")
    if len(set(requested)) != len(requested) or set(requested) - rows.keys():
        raise ValueError("Duplicate or unknown requested ID")
    return requested or [key for key, action in rows.items() if action == "Hold design"]


def audit(path, ids):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("Unexpected ledger columns")
        rows = list(reader)
    if Counter(row["ID"] for row in rows) != Counter(ids):
        raise ValueError("Ledger IDs must match the selected IDs exactly once")
    pending = []
    for row in rows:
        action = row["disposition"]
        if None in row or action not in ACTIONS | {"Pending"}:
            raise ValueError(f"Invalid row or disposition for {row['ID']}")
        required = ["cause", "evidence"]
        if action != "Closed":
            required.append("next")
        if action == "Pending" or any(not (row[k] or "").strip() for k in required):
            pending.append(row["ID"])
    print(dict(Counter(row["disposition"] for row in rows)))
    if pending:
        print("Unfinished:", ", ".join(pending))
        return 1
    print("Accounting complete. Verify evidence and regressions separately.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["init", "check"])
    parser.add_argument("report", type=Path)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    try:
        ids = select(args.report, args.ids)
        if args.mode == "check":
            return audit(args.ledger, ids)
        if args.ledger.resolve().is_relative_to(Path.cwd().resolve()):
            raise ValueError("Choose a run folder outside the checkout")
        with args.ledger.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(FIELDS)
            writer.writerows([key, "", "Pending", "", ""] for key in ids)
        print(f"Queued {len(ids)} IDs")
        return 0
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"Ledger error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
