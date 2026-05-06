# FPS Avatar Studio™ V2 — Status

Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
First Page Strategy™, FPS Avatar Studio™, FPS World Sports™, and MadisonJade™ are trademarks of MadisonJade Pty Ltd.

## CEO instruction

Elli wants V2 to be as good as Synthesia / HeyGen before using it publicly.

Decision implemented:
V2 now has a strict public-use quality gate. The system blocks public use until quality and human QC pass.

## Built today

### 1. V2 quality standard
/Users/ellicakar/first_page_strategy/avatar_studio/v2/V2_QUALITY_STANDARD.md

Defines:
- Synthesia/HeyGen/Hedra quality target
- release gates
- public threshold: 88/100
- client threshold: 92/100
- human signoff requirement
- license/consent requirements

### 2. V2 config
/Users/ellicakar/first_page_strategy/avatar_studio/v2/config/v2_config.json

Defines:
- engines
- gates
- score weights
- hard fail rules
- paths

### 3. V2 render job schema/example
/Users/ellicakar/first_page_strategy/avatar_studio/v2/jobs/example_marcus_worldsports_v2.json

### 4. V2 render job controller
/Users/ellicakar/first_page_strategy/avatar_studio/v2/scripts/v2_render_job.py

Creates:
- render folder
- job copy
- audio file
- owned GPU manifest
- optional internal local preview

### 5. V2 quality gate
/Users/ellicakar/first_page_strategy/avatar_studio/v2/scripts/v2_quality_gate.py

Checks:
- MP4 technical validity
- audio
- duration
- aspect/resolution
- human QC requirement
- public/client pass/fail status

Important: it intentionally blocks public use without human visual score/signoff.

### 6. V2 benchmark preview creator
/Users/ellicakar/first_page_strategy/avatar_studio/v2/scripts/create_benchmark_preview.py

Creates side-by-side Hedra vs candidate preview videos.

### 7. V2 runbook
/Users/ellicakar/first_page_strategy/avatar_studio/v2/V2_RUNBOOK.md

## Test run completed

Created V2 render folder:
/Users/ellicakar/first_page_strategy/avatar_studio/v2/renders/example_marcus_worldsports_v2_20260503_085013

Internal preview generated:
/Users/ellicakar/first_page_strategy/avatar_studio/v2/renders/example_marcus_worldsports_v2_20260503_085013/local_preview/example_marcus_worldsports_v2_local_preview.mp4

Owned GPU manifest generated:
/Users/ellicakar/first_page_strategy/avatar_studio/v2/renders/example_marcus_worldsports_v2_20260503_085013/owned_gpu_manifest.json

Quality scorecard generated:
/Users/ellicakar/first_page_strategy/avatar_studio/v2/scorecards/example_marcus_worldsports_v2_20260503_085022_scorecard.json

Benchmark preview generated:
/Users/ellicakar/first_page_strategy/avatar_studio/v2/benchmarks/hedra_vs_v2_local_preview_marcus_20260503.mp4

## Verdict

V2 scaffold is built.

V2 is not public-ready yet.

Current local preview is only internal and intentionally blocked by quality gate.
This is correct because Elli said: do not use it until it is as good as Synthesia/HeyGen.

## 2026-05-05 update — GPU handoff package added

The next-step GPU package is now built and dry-run verified.

New files:
- `/Users/ellicakar/first_page_strategy/avatar_studio/v2/scripts/package_gpu_job.py`
- `/Users/ellicakar/first_page_strategy/avatar_studio/v2/gpu_worker/requirements-gpu.txt`
- `/Users/ellicakar/first_page_strategy/avatar_studio/v2/gpu_worker/setup_gpu_worker.sh`
- `/Users/ellicakar/first_page_strategy/avatar_studio/v2/gpu_worker/README.md` updated with handoff workflow

Verified handoff package:
- `/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T060151Z`
- `/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T060151Z.zip`

Verified command:

```bash
python3 avatar_studio/v2/scripts/package_gpu_job.py \
  avatar_studio/v2/renders/example_marcus_worldsports_v2_20260503_085013/owned_gpu_manifest.json \
  --zip
```

Dry run of packaged worker succeeded and wrote/updated worker plan/status. Public release remains blocked by design.

## Next technical step

Run the zipped handoff on a rented RTX 4090 / L40S / A6000 worker and wire real model commands:
- LivePortrait HD motion pass
- MuseTalk v1.5 lip-sync pass
- ffmpeg postprocess/upscale/audio normalization
- output: `final_public_candidate.mp4`
- run V2 quality gate vs Hedra baseline

## Operating strategy

Use Hedra for current public/client videos.
Build V2 under strict QC until it reaches Synthesia / HeyGen / Hedra quality and passes public/client gates.

## 2026-05-05 update — quality gate visual QC hardening

V2 quality gate now creates a visual QC contact sheet by default whenever a candidate MP4 is scored. This closes the gap where a technically valid MP4 could produce only JSON metadata without a visual review artifact.

Changed file:
- `/Users/ellicakar/first_page_strategy/avatar_studio/v2/scripts/v2_quality_gate.py`

New/updated behavior:
- resolves `ffmpeg`/`ffprobe` across macOS Homebrew, Linux GPU workers, and PATH instead of hardcoding only `/opt/homebrew/bin/ffprobe`.
- writes contact sheets under `/Users/ellicakar/first_page_strategy/avatar_studio/v2/contact_sheets/` unless `--skip-contact-sheet` is deliberately passed.
- embeds the contact-sheet path in each scorecard JSON.
- still blocks public/client release without human visual score and signoff.

Verification smoke artifact:
- scorecard: `/Users/ellicakar/first_page_strategy/avatar_studio/v2/scorecards/smoke_fmno_v2_qc_cron_20260506_000922_scorecard.json`
- contact sheet: `/Users/ellicakar/first_page_strategy/avatar_studio/v2/contact_sheets/smoke_fmno_v2_qc_cron_20260506_000922_contact_sheet.jpg`

GPU handoff packaging also now rewrites Mac-absolute manifest paths into package-relative paths and includes the bundled `worker/v2_quality_gate.py`, so a rented GPU worker can dry-run and then score `owned_gpu/final_public_candidate.mp4` from the handoff package root without relying on Elli's local filesystem.

Verified portable handoff package:
- `/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T144241Z/`
- `/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T144241Z.zip`
