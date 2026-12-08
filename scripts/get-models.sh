#!/usr/bin/env bash
# Download the Kokoro v1.0 ONNX voice model (Apache-2.0) into models/.
set -euo pipefail
cd "$(dirname "$0")/../models" 2>/dev/null || { mkdir -p "$(dirname "$0")/../models"; cd "$(dirname "$0")/../models"; }
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -f "$f" ] || curl -fL -o "$f" "$base/$f"; done
ls -la
