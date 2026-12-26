#!/bin/bash
set -eu
cd "$(dirname "$0")"
export UV_CACHE_DIR="${UV_CACHE_DIR:-/tmp/voice-uv}"
command -v ffmpeg
test -d .venv || uv venv --python 3.12
uv pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
uv pip install -r requirements.txt
uv pip check
.venv/bin/python voice.py fetch
