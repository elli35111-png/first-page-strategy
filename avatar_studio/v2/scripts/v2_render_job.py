#!/usr/bin/env python3
"""FPS Avatar Studio™ V2 render job scaffold.

This is the V2 controller. It does not pretend the owned engine is public-ready.
It creates a render folder, copies/records source assets, generates audio if needed,
and routes output through the correct engine policy:
- Hedra is allowed for production baseline.
- Local V1 is allowed for internal fallback only.
- Owned LivePortrait+MuseTalk is marked needs_gpu_render until the GPU worker exists.

Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
First Page Strategy™, FPS Avatar Studio™, FPS World Sports™, and MadisonJade™ are trademarks of MadisonJade Pty Ltd.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

ROOT = Path("/Users/ellicakar/first_page_strategy")
V2 = ROOT / "avatar_studio" / "v2"
CONFIG = V2 / "config" / "v2_config.json"
LOCAL_GEN = ROOT / "avatar_studio" / "scripts" / "generate_avatar_card_video.py"
PY = ROOT / "avatar_studio" / ".venv" / "bin" / "python"


def load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text())


def write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False))


def run_local_preview(job: Dict[str, Any], outdir: Path) -> Path:
    title = job["script"]["title"]
    body = job["script"]["body"]
    anchor = job["anchor"]["name"]
    image = job["anchor"]["source_portrait"]
    filename = f"{job['job_id']}_local_preview.mp4"
    cmd = [
        str(PY if PY.exists() else "python3"), str(LOCAL_GEN),
        "--title", title,
        "--script", body,
        "--anchor", anchor,
        "--image", image,
        "--brand", "worldsports" if job.get("channel") == "fps_world_sports" else "fps",
        "--filename", filename,
        "--outdir", str(outdir / "local_preview"),
    ]
    subprocess.run(cmd, check=True)
    return outdir / "local_preview" / filename


def create_audio(job: Dict[str, Any], outdir: Path) -> Path:
    audio_path = job.get("voice", {}).get("audio_path")
    if audio_path:
        src = Path(audio_path)
        dst = outdir / "input" / src.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return dst
    out = outdir / "input" / "voice.aiff"
    out.parent.mkdir(parents=True, exist_ok=True)
    text = job["script"]["body"]
    subprocess.run(["say", "-v", "Daniel", "-r", "178", "-o", str(out), text], check=True)
    return out


def prepare_owned_gpu_manifest(job: Dict[str, Any], outdir: Path, audio: Path) -> Path:
    source_portrait = Path(job["anchor"]["source_portrait"])
    input_dir = outdir / "input"
    input_dir.mkdir(parents=True, exist_ok=True)
    portrait_dst = input_dir / source_portrait.name
    if source_portrait.exists():
        shutil.copy2(source_portrait, portrait_dst)
    manifest = {
        "job_id": job["job_id"],
        "status": "needs_gpu_render",
        "engine_stack": ["LivePortrait", "MuseTalk v1.5", "ffmpeg_post"],
        "source_portrait": str(portrait_dst),
        "speech_audio": str(audio),
        "script": job["script"],
        "expected_outputs": {
            "stage1_liveportrait": str(outdir / "owned_gpu" / "stage1_liveportrait.mp4"),
            "stage2_musetalk": str(outdir / "owned_gpu" / "stage2_musetalk.mp4"),
            "final_public_candidate": str(outdir / "owned_gpu" / "final_public_candidate.mp4"),
        },
        "run_on_gpu": "RTX 4090/L40S/A6000 or better; Mac is orchestration only",
    }
    path = outdir / "owned_gpu_manifest.json"
    write_json(path, manifest)
    return path


def main() -> None:
    ap = argparse.ArgumentParser(description="FPS Avatar Studio V2 render job scaffold")
    ap.add_argument("job_json", type=Path)
    ap.add_argument("--local-preview", action="store_true", help="Generate internal-only local preview using V1 card generator")
    args = ap.parse_args()

    config = load_json(CONFIG)
    job = load_json(args.job_json)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    outdir = V2 / "renders" / f"{job['job_id']}_{timestamp}"
    outdir.mkdir(parents=True, exist_ok=True)

    copied_job = outdir / "job.json"
    write_json(copied_job, job)
    audio = create_audio(job, outdir)
    gpu_manifest = prepare_owned_gpu_manifest(job, outdir, audio)

    outputs: Dict[str, Any] = {
        "job_id": job["job_id"],
        "status": "needs_gpu_render",
        "policy": "not_public_ready_until_quality_gate_passes",
        "render_dir": str(outdir),
        "job_copy": str(copied_job),
        "audio": str(audio),
        "owned_gpu_manifest": str(gpu_manifest),
        "quality_target": config["quality_target"],
    }
    if args.local_preview:
        preview = run_local_preview(job, outdir)
        outputs["local_preview"] = str(preview)
        outputs["status"] = "internal_preview_ready_needs_gpu_render"
    summary_path = outdir / "render_summary.json"
    write_json(summary_path, outputs)
    print(json.dumps(outputs, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
