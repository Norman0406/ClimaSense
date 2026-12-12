#!/usr/bin/env python3
"""Fetch JLCPCB's own footprint of every part number of the parts list into hardware/rev-2.0/jlc/.

check_fab.py lays these drawings (EasyEDA data, one <LCSC>.json per part number) over the
placement file. The folder is not versioned: the drawings are EasyEDA's, not ours to publish.
JLCPCB changes a drawing without notice (the USB connector's was last changed on 2026-08-05), so
fetch them again on the day of the order, before check_fab.py's last run.

  python hardware/rev-2.0/tools/fetch_jlc.py [--missing] [--urls]

Reads the part numbers from fab/climasense-2.0-bom.csv (run gen_fab.py first) and asks
https://easyeda.com/api/products/<LCSC>/components?version=6.4.19.5 for each, one request a
second; a request carries the part number and nothing else. --missing fetches only the numbers the
folder has no file of (none: no request). An answer that is not a footprint is not stored, and the
file in the folder stays. It names the drawings that differ from the folder's copy (title, origin,
pads or holes, which is what check_fab.py reads): run check_fab.py after it.

Written on 2026-12-11, and refused that day: EasyEDA's server (CloudFront) answered every request
of this script, and one of curl, with HTTP 403, "Request blocked". It turns plain script clients
away. This script does not pose as a browser to get past that: it stops at the first refusal and
leaves the folder as it is. The files can then be saved by hand from a browser: --urls lists the
addresses without asking the server (with --missing only those the folder lacks), each to be
saved as <LCSC>.json into the folder. The folder's files on 2026-12-11 are of 2026-12-09, from an
earlier check.
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HW = Path(__file__).resolve().parent.parent
BOM = HW / "fab" / "climasense-2.0-bom.csv"
JLC = HW / "jlc"
URL = "https://easyeda.com/api/products/{}/components?version=6.4.19.5"
LARGEST = 5_000_000              # bytes; the files are 5 to 100 KB


def drawing(text):
    """What check_fab.py reads of a file: the drawing's title, origin, pads and holes. Raises if the text is no footprint."""
    detail = json.loads(text)["result"]["packageDetail"]
    data = detail["dataStr"]
    shapes = sorted(s for s in data["shape"] if s.split("~")[0] in ("PAD", "HOLE"))
    if not shapes:
        raise ValueError("a drawing without pads")
    return str(detail["title"]), str(data["head"]["x"]), str(data["head"]["y"]), shapes


def main():
    if not BOM.exists():
        raise SystemExit("no parts list in fab/: run gen_fab.py first")
    with open(BOM, encoding="utf-8", newline="") as f:
        numbers = sorted({row["LCSC Part #"] for row in csv.DictReader(f)})
    odd = [n for n in numbers if not (n[:1] == "C" and n[1:].isdigit())]
    if odd:
        raise SystemExit(f"not a JLCPCB part number: {', '.join(odd)}")
    JLC.mkdir(exist_ok=True)
    todo = [n for n in numbers if not (JLC / f"{n}.json").exists()] if "--missing" in sys.argv else numbers
    if "--urls" in sys.argv:
        for number in todo:
            print(URL.format(number))
        return
    print(f"{len(numbers)} part numbers in the parts list, {len(todo)} to fetch into {JLC}")
    new, changed, failed = [], [], []
    for i, number in enumerate(todo):
        if i:
            time.sleep(1.0)
        path = JLC / f"{number}.json"
        try:
            with urllib.request.urlopen(URL.format(number), timeout=30) as answer:
                data = answer.read(LARGEST)
            now = drawing(data.decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 429):
                print(f"  {number}: the server refuses this client (HTTP {e.code}). Stopped after {i} of {len(todo)}; "
                      "the files not fetched are as they were.")
                print("  They can be saved by hand from a browser: --urls lists the addresses, "
                      "each saved as <part number>.json into the folder.")
                raise SystemExit(1) from None
            failed.append(number)
            print(f"  {number}: not fetched (HTTP {e.code})")
            continue
        except Exception as e:  # noqa: BLE001 - any failure leaves the folder's file as it is
            failed.append(number)
            print(f"  {number}: not fetched ({type(e).__name__}: {e})")
            continue
        before = None
        if path.exists():
            try:
                before = drawing(path.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001 - a broken file in the folder counts as another drawing
                before = ()
        path.write_bytes(data)
        title = now[0].encode("ascii", "replace").decode()
        if before is None:
            new.append(number)
        elif before != now:
            changed.append(number)
        print(f"  {number}: {title}" + ("" if before == now else ", new in the folder" if before is None else ", THE DRAWING CHANGED"))
    print(f"{len(todo) - len(failed)} fetched: {len(new)} new, {len(changed)} changed"
          + (f" ({', '.join(changed)})" if changed else "") + f", {len(failed)} failed"
          + (f" ({', '.join(failed)})" if failed else ""))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
