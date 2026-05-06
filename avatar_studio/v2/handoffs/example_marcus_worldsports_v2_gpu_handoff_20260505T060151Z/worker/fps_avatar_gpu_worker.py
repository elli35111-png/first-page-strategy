#!/usr/bin/env python3
"""
FPS Avatar Studio™ V2 GPU Worker scaffold.

Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
First Page Strategy™, FPS Avatar Studio™, HoloCaster™, and MadisonJade™ are trademarks of MadisonJade Pty Ltd.

This script is intentionally conservative: it validates a V2 owned_gpu_manifest.json,
creates a deterministic worker plan, and provides clear integration points for
LivePortrait + MuseTalk + ffmpeg postprocess on an NVIDIA GPU machine.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class WorkerPaths:
    manifest_path: Path
    output_dir: Path
    stage1_liveportrait: Path
    stage2_musetalk: Path
    final_public_candidate: Path
    worker_plan: Path
    worker_status: Path


def load_manifest(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Manifest not found: {path}")
    data = json.loads(path.read_text())
    required = ["job_id", "source_portrait", "speech_audio", "expected_outputs"]
    missing = [k for k in required if k not in data]
    if missing:
        raise ValueError(f"Manifest missing required keys: {missing}")
    return data


def resolve_paths(manifest_path: Path, manifest: dict[str, Any]) -> WorkerPaths:
    outputs = manifest["expected_outputs"]
    final_public_candidate = Path(outputs["final_public_candidate"]).expanduser()
    output_dir = final_public_candidate.parent
    return WorkerPaths(
        manifest_path=manifest_path,
        output_dir=output_dir,
        stage1_liveportrait=Path(outputs["stage1_liveportrait"]).expanduser(),
        stage2_musetalk=Path(outputs["stage2_musetalk"]).expanduser(),
        final_public_candidate=final_public_candidate,
        worker_plan=output_dir / "worker_plan.json",
        worker_status=output_dir / "worker_status.json",
    )


def ffprobe_ok(path: Path) -> bool:
    if not path.exists():
        return False
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)]
    result = subprocess.run(cmd, text=True, capture_output=True)
    return result.returncode == 0


def validate_inputs(manifest: dict[str, Any]) -> dict[str, Any]:
    portrait = Path(manifest["source_portrait"]).expanduser()
    audio = Path(manifest["speech_audio"]).expanduser()
    checks = {
        "portrait_exists": portrait.exists(),
        "portrait_path": str(portrait),
        "audio_exists": audio.exists(),
        "audio_path": str(audio),
        "audio_ffprobe_ok": ffprobe_ok(audio),
    }
    if not checks["portrait_exists"]:
        raise FileNotFoundError(f"Source portrait missing: {portrait}")
    if not checks["audio_exists"]:
        raise FileNotFoundError(f"Speech audio missing: {audio}")
    return checks


def write_status(paths: WorkerPaths, status: str, details: dict[str, Any]) -> None:
    paths.output_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "status": status,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "manifest": str(paths.manifest_path),
        "outputs": {
            "stage1_liveportrait": str(paths.stage1_liveportrait),
            "stage2_musetalk": str(paths.stage2_musetalk),
            "final_public_candidate": str(paths.final_public_candidate),
        },
        "details": details,
    }
    paths.worker_status.write_text(json.dumps(payload, indent=2))


def create_worker_plan(manifest: dict[str, Any], paths: WorkerPaths, input_checks: dict[str, Any]) -> dict[str, Any]:
    plan = {
        "job_id": manifest["job_id"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "public_release_allowed": False,
        "release_blocker": "GPU model outputs and V2 quality gate/human signoff required.",
        "input_checks": input_checks,
        "stages": [
            {
                "stage": "liveportrait_motion",
                "status": "pending_gpu_install",
                "input_portrait": manifest["source_portrait"],
                "input_audio": manifest["speech_audio"],
                "output": str(paths.stage1_liveportrait),
                "implementation_note": "Run LivePortrait on NVIDIA GPU. Preserve identity; avoid face drift.",
            },
            {
                "stage": "musetalk_lipsync",
                "status": "pending_gpu_install",
                "input_video": str(paths.stage1_liveportrait),
                "input_audio": manifest["speech_audio"],
                "output": str(paths.stage2_musetalk),
                "implementation_note": "Run MuseTalk v1.5. Prioritize mouth sync and natural jaw motion.",
            },
            {
                "stage": "ffmpeg_postprocess",
                "status": "pending_stage2",
                "input_video": str(paths.stage2_musetalk),
                "output": str(paths.final_public_candidate),
                "implementation_note": "Normalize fps/audio, produce vertical MP4, no UI overlays.",
            },
            {
                "stage": "v2_quality_gate",
                "status": "pending_final_candidate",
                "quality_threshold_public": 88,
                "human_signoff_required": True,
            },
        ],
    }
    paths.output_dir.mkdir(parents=True, exist_ok=True)
    paths.worker_plan.write_text(json.dumps(plan, indent=2))
    return plan


def create_placeholder_copy(paths: WorkerPaths, manifest: dict[str, Any]) -> None:
    """Dry-run convenience only: create no public candidate, but copy inputs into output dir."""
    paths.output_dir.mkdir(parents=True, exist_ok=True)
    for key in ["source_portrait", "speech_audio"]:
        src = Path(manifest[key]).expanduser()
        if src.exists():
            shutil.copy2(src, paths.output_dir / src.name)


def main() -> int:
    parser = argparse.ArgumentParser(description="FPS Avatar Studio V2 GPU Worker scaffold")
    parser.add_argument("manifest", type=Path, help="Path to owned_gpu_manifest.json")
    parser.add_argument("--dry-run", action="store_true", help="Validate and write plan only; do not run GPU models")
    args = parser.parse_args()

    manifest_path = args.manifest.expanduser().resolve()
    manifest = load_manifest(manifest_path)
    paths = resolve_paths(manifest_path, manifest)
    input_checks = validate_inputs(manifest)
    plan = create_worker_plan(manifest, paths, input_checks)

    if args.dry_run:
        create_placeholder_copy(paths, manifest)
        write_status(paths, "dry_run_plan_ready", {"plan": str(paths.worker_plan), "input_checks": input_checks})
        print(json.dumps({
            "ok": True,
            "mode": "dry_run",
            "worker_plan": str(paths.worker_plan),
            "worker_status": str(paths.worker_status),
            "public_release_allowed": False,
        }, indent=2))
        return 0

    write_status(paths, "blocked_pending_gpu_model_install", {
        "reason": "LivePortrait and MuseTalk runners are not installed in this scaffold environment.",
        "plan": str(paths.worker_plan),
        "next": "Install LivePortrait + MuseTalk on NVIDIA GPU worker and wire stage commands.",
    })
    print(json.dumps({
        "ok": False,
        "status": "blocked_pending_gpu_model_install",
        "worker_plan": str(paths.worker_plan),
        "worker_status": str(paths.worker_status),
        "public_release_allowed": False,
    }, indent=2))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
