"""Entry point for portable Windows and macOS binaries."""
import os
import sys
import tempfile
from pathlib import Path

import studio


def main():
    os.environ.setdefault("NEPALI_FONT", str(studio.ROOT/"NotoSansDevanagari-Bold.ttf"))
    if "--self-test" in sys.argv:
        # Use the same first-launch installer that is exposed by the UI.
        if not studio.encoder():
            studio.install_encoder()
        with tempfile.TemporaryDirectory() as tmp:
            out = studio.render("नेपाली अक्षर जाँच।", Path(tmp)/"test", quality=360)
            if out.stat().st_size < 2000 or "नेपाली" not in out.with_suffix(".srt").read_text(encoding="utf-8"):
                raise RuntimeError("The packaged renderer produced no useful output.")
        return
    studio.serve(0, True)


if __name__ == "__main__":
    main()
