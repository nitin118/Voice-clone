#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v uv >/dev/null; then
    echo "Install uv from https://docs.astral.sh/uv/getting-started/installation/ and reopen your terminal."
    exit 1
fi
if [[ ! -x .venv/bin/python ]]; then
    uv venv --python 3.12 .venv
fi
py=.venv/bin/python
uv pip install --python "$py" --index-url https://download.pytorch.org/whl/cpu torch==2.6.0+cpu torchaudio==2.6.0+cpu
uv pip install --python "$py" torch==2.6.0+cpu torchaudio==2.6.0+cpu chatterbox-tts==0.1.7 soundfile==0.14.0
uv pip check --python "$py"
"$py" fetch.py
echo "Ready. Edit turbo/script.txt and run bash turbo/speak.sh from the project root."
