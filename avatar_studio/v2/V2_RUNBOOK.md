# FPS Avatar Studio™ V2 — Runbook

Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
First Page Strategy™, FPS Avatar Studio™, FPS World Sports™, and MadisonJade™ are trademarks of MadisonJade Pty Ltd.

## Goal

Build FPS Avatar Studio™ V2 until it is good enough to compete with Synthesia / HeyGen / Hedra before public use.

## Rule

No V2 video is public until the quality gate says it passes.

## Current commands

Create a V2 render job folder:

```bash
cd /Users/ellicakar/first_page_strategy
avatar_studio/.venv/bin/python avatar_studio/v2/scripts/v2_render_job.py \
  avatar_studio/v2/jobs/example_marcus_worldsports_v2.json \
  --local-preview
```

Run quality gate:

```bash
avatar_studio/.venv/bin/python avatar_studio/v2/scripts/v2_quality_gate.py \
  PATH_TO_CANDIDATE_MP4 \
  --job-id example_marcus_worldsports_v2
```

Create Hedra-vs-candidate benchmark preview:

```bash
avatar_studio/.venv/bin/python avatar_studio/v2/scripts/create_benchmark_preview.py \
  --left avatar_studio/outputs/hedra_worldsports_marcus_batch_20260502/fps_worldsports_daily_20260502_world-sports-daily.mp4 \
  --right PATH_TO_CANDIDATE_MP4 \
  --out avatar_studio/v2/benchmarks/hedra_vs_candidate.mp4
```

## Folder structure

- `avatar_studio/v2/config/` — V2 quality/policy config
- `avatar_studio/v2/jobs/` — render job JSON files
- `avatar_studio/v2/renders/` — generated render folders
- `avatar_studio/v2/scorecards/` — quality gate scorecards
- `avatar_studio/v2/benchmarks/` — side-by-side previews
- `avatar_studio/v2/handoffs/` — future SocialCaster handoffs after pass

## Quality gate

Public gate requires:
- composite score >= 88/100
- human visual score present
- human signoff present
- valid duration
- audio present
- no visible lip/mouth artifacts
- no identity drift
- no license/consent blocker

Client/commercial gate requires:
- score >= 92/100
- license audit green
- consent packet present

## GPU path

Owned true avatar generation still needs GPU worker:
- LivePortrait stage
- MuseTalk v1.5 stage
- ffmpeg post stage

Mac is orchestration/postproduction only.

Recommended first GPU test:
- RTX 4090 / L40S / A6000
- Ubuntu 22.04
- CUDA PyTorch
- LivePortrait + MuseTalk installed

## What exists now

- V1 local unlimited card generator works.
- Hedra talking-avatar baseline works.
- V2 job scaffold exists.
- V2 quality gate exists.
- V2 benchmark preview creator exists.

## Next build target

Create the GPU worker package that can receive `owned_gpu_manifest.json`, run LivePortrait + MuseTalk, return `final_public_candidate.mp4`, then score it against Hedra.

## GPU worker scaffold

Created first scaffold:

```bash
python avatar_studio/v2/gpu_worker/fps_avatar_gpu_worker.py \
  avatar_studio/v2/renders/example_marcus_worldsports_v2_20260503_085013/owned_gpu_manifest.json \
  --dry-run
```

Outputs:
- `avatar_studio/v2/gpu_worker/README.md`
- `avatar_studio/v2/gpu_worker/fps_avatar_gpu_worker.py`
- `avatar_studio/v2/renders/example_marcus_worldsports_v2_20260503_085013/owned_gpu/worker_plan.json`
- `avatar_studio/v2/renders/example_marcus_worldsports_v2_20260503_085013/owned_gpu/worker_status.json`

Current blocker:
- LivePortrait and MuseTalk are not installed/running yet.
- Need NVIDIA GPU worker wiring before V2 can create a real candidate video.
