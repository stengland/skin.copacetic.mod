#!/usr/bin/env python3
"""Package this branch as an installable Kodi zip: dist/<id>-<version>.zip

Raise the version in addon.xml for each new build.
"""
import re, subprocess, xml.dom.minidom, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = re.compile(r"^(\.|build\.py$|publish\.py$|repository/)")

names = subprocess.run(["git", "ls-files", "-z"], cwd=HERE, check=True, capture_output=True, text=True).stdout.split("\0")
files = [n for n in names if n and not SKIP.match(n)]
for n in files:
    if n.endswith(".xml"):
        xml.dom.minidom.parse(str(HERE / n))
addon = xml.dom.minidom.parse(str(HERE / "addon.xml")).documentElement
ident, version = addon.getAttribute("id"), addon.getAttribute("version")

out = HERE / "dist" / f"{ident}-{version}.zip"
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for n in files:
        z.write(HERE / n, f"{ident}/{n}")
print(out, out.stat().st_size, "bytes")
