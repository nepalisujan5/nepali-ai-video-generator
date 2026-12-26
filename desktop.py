"""Entry point for portable Windows and macOS binaries."""
import os
import sys
import tempfile
import traceback
from pathlib import Path

import studio


def main():
    os.environ.setdefault("NEPALI_FONT", str(studio.ROOT/"NotoSansDevanagari-Bold.ttf"))
    if "--self-test" in sys.argv:
        print("Checking packaged renderer", sys.platform, flush=True)
        from PIL import features
        print("RAQM available:", features.check("raqm"), flush=True)
        # Use the same first-launch installer that is exposed by the UI.
        if not studio.encoder():
            studio.install_encoder()
        print("Encoder ready", studio.encoder(), flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            out = studio.render("नेपाली अक्षर जाँच।", Path(tmp)/"test", quality=360)
            if out.stat().st_size < 2000 or "नेपाली" not in out.with_suffix(".srt").read_text(encoding="utf-8"):
                raise RuntimeError("The packaged renderer produced no useful output.")
        return
    studio.serve(0, True)


if __name__ == "__main__":
    if "--self-test" in sys.argv and getattr(sys, "frozen", False):
        # A windowed Windows build has no console. Report exceptions to the
        # test runner instead of opening a modal dialog in unattended CI.
        with open("smoke.log", "w", encoding="utf-8") as log:
            sys.stdout = sys.stderr = log
            try:
                main()
            except Exception:
                traceback.print_exc(file=log)
                raise SystemExit(1)
    else:
        main()
