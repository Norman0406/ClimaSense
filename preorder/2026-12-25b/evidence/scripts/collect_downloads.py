"""Copy the drawings the browser saves into jlc-fresh/, named by the number inside each file. The browser keeps only its last 20 downloads."""
import json, sys, time
from pathlib import Path
src = Path(sys.argv[1]); dst = Path(sys.argv[2]); end = time.time() + 60 * float(sys.argv[3]); want = int(sys.argv[4])
while time.time() < end:
    for f in src.iterdir():
        try:
            raw = f.read_bytes(); n = json.loads(raw)["result"]["lcsc"]["number"]
        except Exception:
            continue
        t = dst / f"{n}.json"
        if not t.exists():
            t.write_bytes(raw); print(time.strftime("%H:%M:%S"), n, len(raw), flush=True)
    if len(list(dst.glob("*.json"))) >= want:
        break
    time.sleep(5)
print("files:", len(list(dst.glob("*.json"))))
