#!/usr/bin/env python3
"""Package this branch as an installable Kodi zip: dist/<id>-<version>.zip

The packed images (Textures.xbt) come from the official Copacetic 2.6.1 release, which is
downloaded once into .cache/. Raise the version in addon.xml for each new build.
"""
import hashlib, re, subprocess, sys, urllib.request, xml.dom.minidom, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = "https://mirrors.kodi.tv/addons/omega/skin.copacetic/skin.copacetic-2.6.1.zip"
SHA256 = "443366dd003a331a2393e23f53ef550d8307ef12187f92b06bf48a0e398b68d2"
SKIP = re.compile(r"^(media/|\.|build\.py$)")

release = HERE / ".cache" / URL.rsplit("/", 1)[1]
if not release.exists():
    release.parent.mkdir(exist_ok=True)
    part = release.with_suffix(".part")
    urllib.request.urlretrieve(URL, part)
    part.rename(release)
if hashlib.sha256(release.read_bytes()).hexdigest() != SHA256:
    sys.exit(f"{release} is not the expected file; delete it and try again")

names = subprocess.run(["git", "ls-files", "-z"], cwd=HERE, check=True, capture_output=True, text=True).stdout.split("\0")
files = [n for n in names if n and not SKIP.match(n)]
for n in files:
    if n.endswith(".xml"):
        xml.dom.minidom.parse(str(HERE / n))
addon = xml.dom.minidom.parse(str(HERE / "addon.xml")).documentElement
ident, version = addon.getAttribute("id"), addon.getAttribute("version")

out = HERE / "dist" / f"{ident}-{version}.zip"
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(release) as r, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for n in files:
        z.write(HERE / n, f"{ident}/{n}")
    z.writestr(f"{ident}/media/Textures.xbt", r.read("skin.copacetic/media/Textures.xbt"), zipfile.ZIP_DEFLATED)
print(out, out.stat().st_size, "bytes")
