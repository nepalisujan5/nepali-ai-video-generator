"""Cross-package Mac app bundles if hosted macOS runners are unavailable.

Uses the SHA-256 verified CPython standalone distributions and Mac wheels only.
Validates the bundle and target architecture. Run separately on a Mac to test it.
"""
import hashlib
import json
import plistlib
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from urllib.request import urlopen


def cmd(*args):
    subprocess.run(list(map(str,args)),check=True)


PYTHON = {
    "x86_64": ("x86_64","Intel","c6383b7e07bfda82bde259e716b1a66b57e794601bc883c4a60a14d5685fa995"),
    "arm64": ("aarch64","AppleSilicon","608715a9847420a9928bdf8d2fb8138b85fdd688880a5f957c25513160597255")
}


def assemble(arch, tmp):
    machine, label, expected = PYTHON[arch]
    base = "https://github.com/astral-sh/python-build-standalone/releases/download/20261215/"
    url = base + "cpython-3.12.16%2B20261215-" + machine + "-apple-darwin-install_only_stripped.tar.gz"
    archive = tmp/"runtime.tar.gz"
    with urlopen(url, timeout=100) as response:
        archive.write_bytes(response.read())
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=expected:
        raise ValueError("Unexpected Python runtime")
    app = tmp/"NepaliVideoStudio.app"
    root = app/"Contents"
    resources = root/"Resources"
    launcher = root/"MacOS"/"NepaliVideoStudio"
    launcher.parent.mkdir(parents=True)
    resources.mkdir()
    with tarfile.open(archive) as tar:
        tar.extractall(resources, filter="data")
    binary = resources/"python/bin/python3.12"
    if arch not in subprocess.check_output(["file",binary],text=True):
        raise ValueError("Wrong binary architecture")
    for filename in ["studio.py","artwork.py","desktop.py","index.html","LICENSE",
                     "FONT-LICENSE.txt","NotoSansDevanagari-Bold.ttf"]:
        shutil.copy(filename, resources)
    wheel_dir = tmp/"wheels"
    cmd(sys.executable,"-m","pip","download","--only-binary=:all:","--platform",
        "macosx_12_0_"+arch,"--python-version","312","-r","requirements.txt","-d",wheel_dir)
    ff, = wheel_dir.glob("imageio_ffmpeg-*.whl")
    with urlopen("https://pypi.org/pypi/imageio-ffmpeg/0.6.0/json", timeout=30) as resp:
        pkg = next(p for p in json.load(resp)["urls"] if p["filename"]==ff.name)
    digest = hashlib.sha256(ff.read_bytes()).hexdigest()
    if digest!=pkg["digests"]["sha256"]:
        raise ValueError("Wrong encoder wheel")
    (resources/"encoder.json").write_text(json.dumps(dict(url=pkg["url"],sha256=digest)))
    ff.unlink()
    target = resources/"python/lib/python3.12/site-packages"
    cmd(sys.executable,"-m","pip","install","--no-deps","--no-index","--no-compile",
        "--only-binary=:all:","--platform","macosx_12_0_"+arch,"--python-version","312",
        "--target",target,*wheel_dir.glob("*.whl"))
    for package in ["PIL","uharfbuzz","edge_tts","freetype","certifi","aiohttp"]:
        assert (target/package).is_dir()
    (resources/"launch.py").write_text("""from pathlib import Path
import studio, desktop
studio.FROZEN = True
studio.OUTPUT = Path.home() / "NepaliVideoStudio" / "exports"
desktop.main()
""")
    launcher.write_text("""#!/bin/sh
set -eu
cd "$(dirname "$0")/../Resources"
exec ./python/bin/python3.12 -E -s -B ./launch.py
""")
    launcher.chmod(0o755)
    cmd("sh","-n",launcher)
    (root/"Info.plist").write_bytes(plistlib.dumps(dict(
        CFBundleName="Nepali Video Studio",CFBundleDisplayName="Nepali Video Studio",
        CFBundleExecutable=launcher.name,CFBundleIdentifier="org.nepalisujan5.nepalivideostudio",
        CFBundlePackageType="APPL",CFBundleVersion="1",CFBundleShortVersionString="1.0.0",
        LSMinimumSystemVersion="12.0",LSUIElement=True)))
    out = Path("dist").resolve()/f"NepaliVideoStudio-Mac-{label}.zip"
    out.parent.mkdir(exist_ok=True)
    subprocess.run(["zip","-qry",out,app.name],cwd=tmp,check=True)
    cmd("unzip","-tq",out)


if __name__=="__main__":
    for arch in (sys.argv[1:] or list(PYTHON)):
        with tempfile.TemporaryDirectory() as tmp:
            assemble(arch,Path(tmp))
