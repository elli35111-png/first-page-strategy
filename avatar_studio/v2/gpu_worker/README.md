# FPS Avatar Studio™ V2 GPU Worker

Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
First Page Strategy™, FPS Avatar Studio™, HoloCaster™, and MadisonJade™ are trademarks of MadisonJade Pty Ltd.

## Purpose

This worker is the owned-engine path for FPS Avatar Studio™ V2. It exists so we stop making placeholder videos and start producing real GPU-rendered avatar candidates that can be judged against Hedra / HeyGen / Synthesia.

Input:
- `owned_gpu_manifest.json`

Target output:
- `owned_gpu/final_public_candidate.mp4`

Pipeline target:
1. LivePortrait HD motion stage
2. MuseTalk v1.5 lip-sync stage
3. ffmpeg postprocess / brand-safe output / audio normalization
4. V2 quality gate against Hedra baseline
5. human scorecard + Elli signoff before public/client use

## Current state

This package is now GPU-handoff ready. It can create a self-contained job package for a rented NVIDIA GPU box.

Recommended GPU:
- RTX 4090
- L40S
- A6000

Recommended OS:
- Ubuntu 22.04
- CUDA PyTorch

## Package a GPU job on Elli's Mac

From repo root:

```bash
python3 avatar_studio/v2/scripts/package_gpu_job.py \
  avatar_studio/v2/renders/example_marcus_worldsports_v2_20260503_085013/owned_gpu_manifest.json \
  --zip
```

Output goes under:

```text
avatar_studio/v2/handoffs/*_gpu_handoff_*.zip
```

Send that zip to the GPU host.

## Set up the GPU host

On the GPU box:

```bash
unzip *_gpu_handoff_*.zip
cd *_gpu_handoff_*
chmod +x worker/setup_gpu_worker.sh
FPS_AVATAR_WORKER_DIR="$PWD/worker" worker/setup_gpu_worker.sh
source ~/fps_avatar_gpu/venv/bin/activate
python worker/fps_avatar_gpu_worker.py job/owned_gpu_manifest.json --dry-run
```

Run commands from the handoff package root so package-relative `job/input/*`, `owned_gpu/*`, `docs/*`, `scorecards/*`, and `contact_sheets/*` paths resolve correctly.

The setup script installs CUDA PyTorch, base Python dependencies, and clones LivePortrait + MuseTalk.

## Real GPU run

The current worker still writes the deterministic plan first. The real model commands need to be wired on the GPU box:

```bash
python worker/fps_avatar_gpu_worker.py job/owned_gpu_manifest.json
```

Expected real output:

```text
owned_gpu/final_public_candidate.mp4
```

Before handoff to human review, run the engineering verifier:

```bash
python worker/fps_avatar_gpu_worker.py job/owned_gpu_manifest.json --verify-final-candidate
```

The verifier refuses completion unless `owned_gpu/final_public_candidate.mp4` exists, ffprobe passes, the output is 1080×1920 with audio, the filename is not a Make-public route prefix, and the bundled V2 quality gate creates both a scorecard and contact sheet. It still returns `public_release_allowed: false`; human score/signoff remains mandatory.

## Public-use rule

The scaffold intentionally refuses public release. Public/client release requires:
- `final_public_candidate.mp4` exists
- V2 quality gate score >= 88/100 for FPS public channel use
- V2 quality gate score >= 92/100 for client/commercial product use
- human visual score
- human signoff
- no identity drift
- no visible lip/mouth artifacts
- no non-commercial dependency in public/client output
- consent/license packet for client/commercial output

## CEO rule

HoloCaster™ / FPS Avatar Studio™ owned output must not be public until it reaches Synthesia / HeyGen / Hedra quality. Hedra remains the production fallback until this worker produces a benchmark-winning candidate.
