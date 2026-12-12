#!/usr/bin/env python3
"""Pack the guide into one zip for sharing.

    python3 -I _tools/make_zip.py [output.zip]

Default output: ../cmpe249-final-guide.zip (next to the guide folder). The zip holds one folder,
cmpe249-final-guide/, with only what a reader needs: pages and assets. Build tools and the
source fragments (_tools/, _mock*.html, _compare*.json) are left out.
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "cmpe249-final-guide"
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / f"{NAME}.zip"

files = []
for p in sorted(ROOT.rglob("*")):
    rel = p.relative_to(ROOT)
    if not p.is_file() or any(part.startswith((".", "_")) for part in rel.parts) or p.suffix == ".md":
        continue
    if p.suffix not in (".html", ".css", ".js"):
        sys.exit(f"unexpected file type, not packed: {rel}")
    files.append((p, rel))

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p, rel in files:
        z.write(p, f"{NAME}/{rel.as_posix()}")
print(f"{out}: {len(files)} files, {out.stat().st_size / 1024:.0f} KB")
