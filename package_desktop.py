"""Build on each target OS. Font, copyright and license files are staged by CI."""
import hashlib
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.request import urlopen


def check_call(*args):
    try:
        subprocess.run(list(map(str, args)), check=True, timeout=360)
    finally:
        if "--self-test" in args and Path("smoke.log").exists():
            print(Path("smoke.log").read_text(encoding="utf-8").encode("ascii","backslashreplace").decode())


def prepare_encoder():
    # Keep FFmpeg separate. A missing encoder can be installed from the exact
    # upstream wheel after a user clicks Download. No wheel code is imported.
    folder = Path("build/wheel")
    folder.mkdir(exist_ok=True, parents=True)
    check_call(sys.executable, "-m", "pip", "download", "imageio-ffmpeg==0.6.0",
               "--only-binary=:all:", "--no-deps", "-d", folder)
    wheel, = folder.glob("*.whl")
    digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
    with urlopen("https://pypi.org/pypi/imageio-ffmpeg/0.6.0/json", timeout=30) as res:
        pkg = next(p for p in json.load(res)["urls"] if p["filename"] == wheel.name)
    if pkg["digests"]["sha256"] != digest:
        raise ValueError("Wheel does not match PyPI metadata")
    Path("encoder.json").write_text(json.dumps({"url":pkg["url"], "sha256":digest}), encoding="utf-8")


def build():
    if sys.platform not in ("darwin","win32"):
        raise RuntimeError("Build this package on macOS or Windows.")
    prepare_encoder()
    mac = sys.platform == "darwin"
    name = "NepaliVideoStudio"
    spec = ["--name", name, "--noconfirm", "--windowed", "--onedir", "--noupx",
            "--exclude-module", "imageio_ffmpeg", "--collect-data", "certifi", "--collect-all", "uharfbuzz",
            "--collect-all", "freetype"]
    for file in ("index.html","encoder.json","NotoSansDevanagari-Bold.ttf","FONT-LICENSE.txt","LICENSE"):
        spec.extend(["--add-data", f"{file}:."])
    check_call(sys.executable, "-m", "PyInstaller", *spec, "desktop.py")
    folder = Path("dist")
    if mac:
        label = "Mac-AppleSilicon" if platform.machine()=="arm64" else "Mac-Intel"
        app = folder/(name+".app")
        check_call(app/"Contents"/"MacOS"/name, "--self-test")
        check_call("ditto", "-c", "-k", "--sequesterRsrc", "--keepParent", app,
                   folder/f"{name}-{label}.zip")
    else:
        check_call(folder/name/(name+".exe"), "--self-test")
        shutil.make_archive(str(folder/f"{name}-Windows-x64"), "zip", str(folder), name)


if __name__ == "__main__":
    build()
