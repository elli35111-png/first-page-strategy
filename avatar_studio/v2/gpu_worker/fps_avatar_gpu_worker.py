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
import os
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


def tool_path(name: str) -> str:
    """Resolve ffmpeg/ffprobe on macOS dev hosts and Linux GPU workers."""
    found = shutil.which(name)
    if found:
        return found
    for candidate in (f"/opt/homebrew/bin/{name}", f"/usr/local/bin/{name}", f"/usr/bin/{name}"):
        if Path(candidate).exists():
            return candidate
    raise FileNotFoundError(f"{name} not found; install ffmpeg before running final candidate verification")


def ffprobe_metadata(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"exists": False, "error": "missing_file"}
    proc = subprocess.run(
        [
            tool_path("ffprobe"),
            "-v",
            "error",
            "-show_entries",
            "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate",
            "-of",
            "json",
            str(path),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return {"exists": True, "ffprobe_ok": False, "stderr": proc.stderr.strip()}
    data = json.loads(proc.stdout)
    data["exists"] = True
    data["ffprobe_ok"] = True
    return data


def video_stream(meta: dict[str, Any]) -> dict[str, Any]:
    return next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), {})


def has_audio(meta: dict[str, Any]) -> bool:
    return any(s.get("codec_type") == "audio" for s in meta.get("streams", []))


def quality_gate_script() -> Path | None:
    """Find the bundled/source V2 quality gate script."""
    here = Path(__file__).resolve()
    candidates = [
        here.parent / "v2_quality_gate.py",  # packaged GPU handoff
        here.parents[1] / "scripts" / "v2_quality_gate.py",  # source tree: v2/scripts
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def quality_gate_env() -> dict[str, str]:
    """Use package-local config/scorecard/contact-sheet dirs when available."""
    env = os.environ.copy()
    package_root = Path.cwd()
    package_config = package_root / "docs" / "v2_config.json"
    if package_config.exists():
        env.setdefault("FPS_AVATAR_V2_CONFIG", str(package_config))
        env.setdefault("FPS_AVATAR_V2_SCORE_DIR", str(package_root / "scorecards"))
        env.setdefault("FPS_AVATAR_V2_CONTACT_SHEET_DIR", str(package_root / "contact_sheets"))
    return env


def run_quality_gate(paths: WorkerPaths, manifest: dict[str, Any]) -> dict[str, Any]:
    script = quality_gate_script()
    if not script:
        return {"attempted": False, "passed": False, "error": "missing_v2_quality_gate_script"}
    cmd = [
        sys.executable,
        str(script),
        str(paths.final_public_candidate),
        "--job-id",
        str(manifest["job_id"]),
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False, env=quality_gate_env())
    result: dict[str, Any] = {
        "attempted": True,
        "returncode": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
        "passed": False,
    }
    try:
        parsed = json.loads(proc.stdout)
        result["parsed"] = parsed
        result["scorecard"] = parsed.get("scorecard")
        result["contact_sheet"] = parsed.get("contact_sheet")
        result["passes_public_gate"] = bool(parsed.get("passes_public_gate"))
        result["passes_client_gate"] = bool(parsed.get("passes_client_gate"))
        result["passed"] = proc.returncode == 0 and bool(parsed.get("scorecard")) and bool(parsed.get("contact_sheet"))
    except Exception as exc:
        result["parse_error"] = str(exc)
    return result


def verify_final_candidate(paths: WorkerPaths, manifest: dict[str, Any]) -> dict[str, Any]:
    """Refuse to treat a GPU render as finished unless postprocess + QC artifacts exist."""
    meta = ffprobe_metadata(paths.final_public_candidate)
    v = video_stream(meta)
    duration = float(meta.get("format", {}).get("duration") or 0) if meta.get("format") else 0.0
    width = int(v.get("width") or 0)
    height = int(v.get("height") or 0)
    checks = {
        "final_candidate_exists": paths.final_public_candidate.exists(),
        "ffprobe_ok": bool(meta.get("ffprobe_ok")),
        "duration_valid": 5 <= duration <= 180,
        "has_audio": has_audio(meta),
        "vertical_full_hd": width == 1080 and height == 1920,
        "filename_is_not_public_route": not paths.final_public_candidate.name.lower().startswith(("fps_tv_", "fps_india_", "fps_brasil_", "fpa_")),
    }
    hard_fails = [name for name, ok in checks.items() if not ok]
    qg = None
    if not hard_fails:
        qg = run_quality_gate(paths, manifest)
        if not qg.get("passed"):
            hard_fails.append("v2_quality_gate_artifacts_missing_or_failed")
        if qg.get("passes_public_gate") or qg.get("passes_client_gate"):
            hard_fails.append("unexpected_public_or_client_gate_pass_without_manual_release_review")
    report = {
        "verified_at": datetime.now(timezone.utc).isoformat(),
        "job_id": manifest["job_id"],
        "candidate": str(paths.final_public_candidate),
        "public_release_allowed": False,
        "checks": checks,
        "metadata": meta,
        "quality_gate": qg,
        "hard_fails": hard_fails,
        "status": "engineering_verified_ready_for_human_review" if not hard_fails else "blocked_final_candidate_not_verified",
        "note": "This verifier never grants public/client release; it only confirms engineering artifacts for human QC.",
    }
    paths.output_dir.mkdir(parents=True, exist_ok=True)
    out = paths.output_dir / "final_candidate_verification.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    write_status(paths, report["status"], {"verification": str(out), "hard_fails": hard_fails})
    return {"verification": str(out), **report}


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
    parser.add_argument("--verify-final-candidate", action="store_true", help="Verify owned_gpu/final_public_candidate.mp4 with ffprobe + bundled V2 quality gate artifacts")
    args = parser.parse_args()

    manifest_path = args.manifest.expanduser().resolve()
    manifest = load_manifest(manifest_path)
    paths = resolve_paths(manifest_path, manifest)
    input_checks = validate_inputs(manifest)
    plan = create_worker_plan(manifest, paths, input_checks)

    if args.verify_final_candidate:
        verification = verify_final_candidate(paths, manifest)
        print(json.dumps(verification, indent=2, ensure_ascii=False))
        return 0 if verification["status"] == "engineering_verified_ready_for_human_review" else 3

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
