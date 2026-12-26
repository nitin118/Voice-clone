#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -x .venv/bin/python || ! -f turbo-ref.wav ]]; then
    echo "Run bash turbo/setup.sh from the project root first."
    exit 1
fi
exec .venv/bin/python -u speak.py
