"""Refresh existing manifest entries only after reviewing deliberate edits."""
import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = ROOT / "SHA256SUMS"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--write",action="store_true",help="Write reviewed changes. Default is preview.")
args = parser.parse_args()
lines=[]
for line in manifest.read_text(encoding="utf-8").splitlines():
    old, name=line.split("  ",1)
    path=ROOT / name
    if not path.resolve().is_relative_to(ROOT) or path.is_symlink() or not path.is_file():
        raise SystemExit(f"Review missing or unsafe file: {name}")
    new=hashlib.sha256(path.read_bytes()).hexdigest()
    if new!=old:
        print("Changed:", name)
    lines.append(f"{new}  {name}\n")
if args.write:
    manifest.write_text("".join(lines), encoding="utf-8", newline="\n")
    print("Updated existing entries. Run python3 scripts/verify_release.py.")
else:
    print("Preview only. New files are never added automatically.")
