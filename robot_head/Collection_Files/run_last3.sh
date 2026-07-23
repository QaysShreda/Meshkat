#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORTAUDIO_LIB="$SCRIPT_DIR/vendor/portaudio/usr/lib/aarch64-linux-gnu"

export LD_LIBRARY_PATH="$PORTAUDIO_LIB${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export LIBRARY_PATH="$PORTAUDIO_LIB${LIBRARY_PATH:+:$LIBRARY_PATH}"

cd "$SCRIPT_DIR"
exec python3 last3.py
