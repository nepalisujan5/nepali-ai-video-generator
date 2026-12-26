#!/bin/bash
# macOS launcher. Install only into this project's virtual environment.
set -eu
cd "$(dirname "$0")"
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
if ! command -v ffmpeg >/dev/null; then
  echo "FFmpeg was not found. See README.md for setup."
  exit 1
fi
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3,10))'; then
  echo "Please install Python 3.10 or later. See README.md."
  exit 1
fi
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
if ! .venv/bin/python -c 'import PIL, edge_tts' 2>/dev/null; then
  .venv/bin/python -m pip install -r requirements.txt
fi
exec .venv/bin/python studio.py
