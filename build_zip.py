#!/usr/bin/env python3
"""Build dist/ShieldingCan-<version>.zip for KiCad's "Install from File"."""
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = {
    "LICENSE": "plugins/LICENSE",
    "src/__init__.py": "plugins/__init__.py",
    "src/shieldingcan.py": "plugins/shieldingcan.py",
    "src/shieldingcan.png": "plugins/shieldingcan.png",
    "resourses/shieldingcan.png": "resources/icon.png",
}

source = (ROOT / "src/shieldingcan.py").read_text(encoding="utf-8")
match = re.search(r'^VERSION = "(\d{1,4}\.\d{1,4}\.\d{1,6})"', source, re.M)
if match is None:
    raise SystemExit('VERSION in src/shieldingcan.py must have three numbers, like "0.5.2" (KiCad allows no more).')
version = match.group(1)
metadata = json.loads((ROOT / "metadata.json").read_text(encoding="utf-8"))
metadata["versions"][0]["version"] = version

out = ROOT / "dist" / f"ShieldingCan-{version}.zip"
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("metadata.json", json.dumps(metadata, indent=2, ensure_ascii=False))
    for src, dst in FILES.items():
        z.write(ROOT / src, dst)

with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert set(z.namelist()) == {"metadata.json", *FILES.values()}
print(out)
