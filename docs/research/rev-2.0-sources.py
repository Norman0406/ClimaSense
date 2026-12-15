"""Verify or restore the local Rev 2.0 primary sources. Offline unless --download."""
import argparse
import csv
import hashlib
from pathlib import Path
import subprocess
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEST = ROOT / "hardware/rev-2.0/build/reference"


def valid(data, digest):
    return data.startswith(b"%PDF") and hashlib.sha256(data).hexdigest() == digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="try HTTPS for missing files only")
    args = parser.parse_args()
    common = subprocess.check_output(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                     cwd=ROOT, text=True).strip()
    cache = Path(common) / "climasense-reference"
    cache.mkdir(exist_ok=True)
    DEST.mkdir(parents=True, exist_ok=True)
    with Path(__file__).with_suffix(".csv").open(encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
    errors = 0
    for row in rows:
        digest, name, url = row["sha256"], row["file"], row["url"]
        if Path(name).name != name or not name.endswith(".pdf") or len(digest) != 64 or not all(
                c in "0123456789abcdef" for c in digest) or not url.startswith("https://"):
            raise ValueError(name)
        local, shared = DEST / name, cache / (digest + ".pdf")
        try:
            if shared.exists() or local.exists():
                data = (local if local.exists() else shared).read_bytes()
            elif args.download and row["source"] != "Standard index":
                with urllib.request.urlopen(url, timeout=30) as response:
                    data = response.read(64 * 1024**2)
            else:
                raise ValueError("missing PDF")
            if not valid(data, digest) or (shared.exists() and not valid(shared.read_bytes(), digest)):
                raise ValueError("unexpected content or revision, compare before changing the manifest")
            for path in (local, shared):
                if not path.exists():
                    with path.open("xb") as out:
                        out.write(data)
        except (ValueError, OSError) as error:
            print(name, error, url)
            errors += 1
    print(f"{len(rows)-errors}/{len(rows)} verified PDFs, {errors} unresolved")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
