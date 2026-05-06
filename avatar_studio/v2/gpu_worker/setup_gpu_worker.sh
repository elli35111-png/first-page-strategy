#!/usr/bin/env bash
set -euo pipefail

# FPS Avatar Studio™ V2 GPU setup script
# Run on a fresh NVIDIA GPU box (RTX 4090 / L40S / A6000 preferred).
# Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.

ROOT="${FPS_AVATAR_GPU_ROOT:-$HOME/fps_avatar_gpu}"
PYTHON_BIN="${PYTHON_BIN:-python3}"
mkdir -p "$ROOT/models" "$ROOT/repos" "$ROOT/cache" "$ROOT/jobs"
cd "$ROOT"

if [ ! -d venv ]; then
  "$PYTHON_BIN" -m venv venv
fi
source venv/bin/activate
python -m pip install --upgrade pip wheel setuptools

# CUDA PyTorch. If host uses a different CUDA version, override before running.
TORCH_INDEX_URL="${TORCH_INDEX_URL:-https://download.pytorch.org/whl/cu121}"
pip install torch torchvision torchaudio --index-url "$TORCH_INDEX_URL"
pip install -r "${FPS_AVATAR_WORKER_DIR:-.}/requirements-gpu.txt"

cd "$ROOT/repos"
if [ ! -d LivePortrait ]; then
  git clone https://github.com/KwaiVGI/LivePortrait.git
fi
if [ ! -d MuseTalk ]; then
  git clone https://github.com/TMElyralab/MuseTalk.git
fi

# Install upstream packages. Keep each in editable mode when possible.
cd "$ROOT/repos/LivePortrait"
pip install -r requirements.txt || true
pip install -e . || true

cd "$ROOT/repos/MuseTalk"
pip install -r requirements.txt || true
pip install -e . || true

cat > "$ROOT/GPU_READY.txt" <<EOF
FPS Avatar Studio V2 GPU environment prepared.
Next:
1. Place job package under: $ROOT/jobs/<job_id>
2. Activate: source $ROOT/venv/bin/activate
3. Run worker with real stage commands or dry-run:
   python fps_avatar_gpu_worker.py <owned_gpu_manifest.json> --dry-run
EOF

echo "GPU setup complete at $ROOT"
