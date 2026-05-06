# FPS Avatar Studio™ V2 GPU handoff — example_marcus_worldsports_v2

Created: 20260505T060151Z

## Goal
Produce a real owned-avatar candidate and benchmark it against Hedra/Synthesia-level quality.
Public/client use is blocked until the V2 quality gate passes and Elli signs off.

## Run on GPU host

```bash
cd worker
chmod +x setup_gpu_worker.sh
FPS_AVATAR_WORKER_DIR="$PWD" ./setup_gpu_worker.sh
source ~/fps_avatar_gpu/venv/bin/activate
python worker/fps_avatar_gpu_worker.py job/owned_gpu_manifest.json --dry-run
```

## Real render stages
The current worker writes a deterministic plan. The GPU host must wire:
1. LivePortrait HD motion pass
2. MuseTalk v1.5 lip-sync pass
3. ffmpeg postprocess/upscale/normalize
4. V2 quality gate + human scorecard
5. Hedra side-by-side benchmark

## Included files
{
  "manifest": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T060151Z/job/owned_gpu_manifest.json",
  "source_portrait": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T060151Z/job/input/openai_codex_gpt-image-2-high_20260502_225026_3a8fd6d4.png",
  "speech_audio": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T060151Z/job/input/voice.aiff",
  "worker": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T060151Z/worker/fps_avatar_gpu_worker.py",
  "requirements": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T060151Z/worker/requirements-gpu.txt",
  "setup": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T060151Z/worker/setup_gpu_worker.sh",
  "quality_standard": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T060151Z/docs/V2_QUALITY_STANDARD.md",
  "runbook": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T060151Z/docs/V2_RUNBOOK.md",
  "config": "/Users/ellicakar/first_page_strategy/avatar_studio/v2/handoffs/example_marcus_worldsports_v2_gpu_handoff_20260505T060151Z/docs/v2_config.json"
}
