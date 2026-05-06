# FPS Avatar Studio™ V2 GPU handoff — example_marcus_worldsports_v2

Created: 20260505T211635Z

## Goal
Produce a real owned-avatar candidate and benchmark it against Hedra/Synthesia-level quality.
Public/client use is blocked until the V2 quality gate passes and Elli signs off.

## Run on GPU host

```bash
cd example_marcus_worldsports_v2_gpu_handoff_20260505T211635Z
chmod +x worker/setup_gpu_worker.sh
FPS_AVATAR_WORKER_DIR="$PWD/worker" worker/setup_gpu_worker.sh
source ~/fps_avatar_gpu/venv/bin/activate
python worker/fps_avatar_gpu_worker.py job/owned_gpu_manifest.json --dry-run
```

After a real render creates `owned_gpu/final_public_candidate.mp4`, run the bundled engineering verifier from the package root:

```bash
python worker/fps_avatar_gpu_worker.py job/owned_gpu_manifest.json --verify-final-candidate
```

The verifier runs ffprobe and the bundled V2 quality gate. It refuses completion unless the candidate is a valid 1080×1920 MP4 with audio and the quality gate creates a scorecard plus contact sheet. It still sets `public_release_allowed: false` until human visual score/signoff.

You can also run the bundled V2 quality gate directly:

```bash
FPS_AVATAR_V2_CONFIG="$PWD/docs/v2_config.json" \
FPS_AVATAR_V2_SCORE_DIR="$PWD/scorecards" \
FPS_AVATAR_V2_CONTACT_SHEET_DIR="$PWD/contact_sheets" \
python worker/v2_quality_gate.py owned_gpu/final_public_candidate.mp4 --job-id example_marcus_worldsports_v2
```

The gate writes a JSON scorecard plus contact sheet and remains blocked until a human visual score/signoff is added.

## Real render stages
The current worker writes a deterministic plan. The GPU host must wire:
1. LivePortrait HD motion pass
2. MuseTalk v1.5 lip-sync pass
3. ffmpeg postprocess/upscale/normalize
4. V2 quality gate + human scorecard
5. Hedra side-by-side benchmark

## Included files
{
  "source_portrait": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T211635Z/job/input/openai_codex_gpt-image-2-high_20260502_225026_3a8fd6d4.png",
  "speech_audio": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T211635Z/job/input/voice.aiff",
  "manifest": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T211635Z/job/owned_gpu_manifest.json",
  "worker": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T211635Z/worker/fps_avatar_gpu_worker.py",
  "quality_gate_script": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T211635Z/worker/v2_quality_gate.py",
  "requirements": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T211635Z/worker/requirements-gpu.txt",
  "setup": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T211635Z/worker/setup_gpu_worker.sh",
  "quality_standard": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T211635Z/docs/V2_QUALITY_STANDARD.md",
  "runbook": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T211635Z/docs/V2_RUNBOOK.md",
  "config": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T211635Z/docs/v2_config.json"
}
