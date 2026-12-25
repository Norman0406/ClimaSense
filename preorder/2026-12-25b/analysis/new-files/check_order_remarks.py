"""Check the two remarks for JLCPCB's order form in docs/hardware/ordering.md.

The form takes 200 characters as PCB remark and 500 as assembly remark (read 2026-12-25). Nothing is attached to the
order, so both must fit, and the PCB remark must name exactly the stretches of the board's edge that the page's list
leaves open for tabs.

Run it with the normal Python:  python hardware/rev-2.0/tools/check_order_remarks.py
"""
import re
import sys
from pathlib import Path

ORDERING = Path(__file__).resolve().parents[3] / "docs" / "hardware" / "ordering.md"
WIDTH = 127             # of the board, mm
LIMITS = {"PCB remark": 200, "Assembly remark": 500}


def stretches(text):
    """The no-tab stretches of ordering.md: {"top": [(0, 7), ...], "bottom": [...]}."""
    m = re.search(r"No tab in any of the \d+ stretches[^:]*: top ([^;]*) mm; bottom ([^.]*) mm\.", text)
    if not m:
        sys.exit(f"list of the stretches without a tab: not found in {ORDERING}")
    return {k: [tuple(int(v) for v in s.split("–")) for s in part.split(", ")]
            for k, part in zip(("top", "bottom"), m.groups())}


def gaps(red):
    ends = [0] + [v for s in red for v in s] + [WIDTH]
    return [(a, b) for a, b in zip(ends[::2], ends[1::2]) if b > a]


def main():
    text, remarks = ORDERING.read_text(encoding="utf-8"), {}
    for name, limit in LIMITS.items():
        found = re.findall(rf"\*\*{name}\*\*[^\n]*\n\n\s*> ([^\n]+)\n", text)
        if len(found) != 1:
            sys.exit(f"{name}: found {len(found)} times in {ORDERING}")
        remark = remarks[name] = found[0]
        if len(remark) > limit or not remark.isascii() or not remark.isprintable():
            sys.exit(f"{name}: {len(remark)} characters, at most {limit}, plain ASCII only")
        if re.search(r"pdf|attach", remark, re.I):
            sys.exit(f"{name}: nothing is attached to the order")
        print(f"{name}: {len(remark)} of {limit} characters")
    green = {k: ",".join(f"{a}-{b}" for a, b in gaps(v)) for k, v in stretches(text).items()}
    want, pcb = f"top {green['top']}; bottom {green['bottom']}", remarks["PCB remark"]
    if want not in pcb or re.search(r"\d+-\d+", pcb.replace(want, "")):
        sys.exit(f"PCB remark: must name exactly these stretches for tabs: {want}")
    print("Tab stretches as in the page's list:", want)


if __name__ == "__main__":
    main()
