#!/usr/bin/env python3
"""
Package an FPS Avatar Studio™ V2 render job for a rented NVIDIA GPU worker.

Creates a self-contained folder/zip with:
- owned_gpu_manifest.json
- source portrait
- speech audio
- gpu worker script
- V2 quality gate script
- GPU setup instructions
- quality standard/runbook references

Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
import shutil
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

V2_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = V2_ROOT.parents[1]
WORKER_DIR = V2_ROOT / "gpu_worker"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def copy_file(src: Path, dst: Path) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return str(dst)


def write_packaged_manifest(original: dict[str, Any], dst: Path, portrait_name: str, audio_name: str) -> str:
    """Rewrite Mac-absolute paths into portable package-relative paths for GPU hosts."""
    packaged = dict(original)
    packaged["source_portrait"] = f"job/input/{portrait_name}"
    packaged["speech_audio"] = f"job/input/{audio_name}"
    packaged["expected_outputs"] = {
        "stage1_liveportrait": "owned_gpu/stage1_liveportrait.mp4",
        "stage2_musetalk": "owned_gpu/stage2_musetalk.mp4",
        "final_public_candidate": "owned_gpu/final_public_candidate.mp4",
    }
    packaged["packaging_note"] = "Paths are package-relative; run worker commands from the handoff package root."
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(packaged, indent=2, ensure_ascii=False))
    return str(dst)


def zip_dir(folder: Path, zip_path: Path) -> None:
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in folder.rglob("*"):
            if p.is_file():
                z.write(p, p.relative_to(folder.parent))


def main() -> int:
    ap = argparse.ArgumentParser(description="Package FPS Avatar Studio V2 job for GPU worker")
    ap.add_argument("manifest", type=Path, help="Path to owned_gpu_manifest.json")
    ap.add_argument("--out-dir", type=Path, default=V2_ROOT / "handoffs", help="Output handoff directory")
    ap.add_argument("--zip", action="store_true", help="Also create .zip archive")
    args = ap.parse_args()

    manifest_path = args.manifest.expanduser().resolve()
    manifest = load_json(manifest_path)
    job_id = manifest.get("job_id") or manifest_path.parent.name
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    package_dir = args.out_dir.expanduser().resolve() / f"{job_id}_gpu_handoff_{stamp}"
    package_dir.mkdir(parents=True, exist_ok=True)

    portrait = Path(manifest["source_portrait"]).expanduser().resolve()
    audio = Path(manifest["speech_audio"]).expanduser().resolve()
    if not portrait.exists():
        raise FileNotFoundError(portrait)
    if not audio.exists():
        raise FileNotFoundError(audio)

    files = {}
    files["source_portrait"] = copy_file(portrait, package_dir / "job" / "input" / portrait.name)
    files["speech_audio"] = copy_file(audio, package_dir / "job" / "input" / audio.name)
    files["manifest"] = write_packaged_manifest(manifest, package_dir / "job" / "owned_gpu_manifest.json", portrait.name, audio.name)
    files["worker"] = copy_file(WORKER_DIR / "fps_avatar_gpu_worker.py", package_dir / "worker" / "fps_avatar_gpu_worker.py")
    files["quality_gate_script"] = copy_file(V2_ROOT / "scripts" / "v2_quality_gate.py", package_dir / "worker" / "v2_quality_gate.py")
    files["requirements"] = copy_file(WORKER_DIR / "requirements-gpu.txt", package_dir / "worker" / "requirements-gpu.txt")
    files["setup"] = copy_file(WORKER_DIR / "setup_gpu_worker.sh", package_dir / "worker" / "setup_gpu_worker.sh")
    files["quality_standard"] = copy_file(V2_ROOT / "V2_QUALITY_STANDARD.md", package_dir / "docs" / "V2_QUALITY_STANDARD.md")
    files["runbook"] = copy_file(V2_ROOT / "V2_RUNBOOK.md", package_dir / "docs" / "V2_RUNBOOK.md")
    files["config"] = copy_file(V2_ROOT / "config" / "v2_config.json", package_dir / "docs" / "v2_config.json")

    readme = f"""# FPS Avatar Studio™ V2 GPU handoff — {job_id}

Created: {stamp}

## Goal
Produce a real owned-avatar candidate and benchmark it against Hedra/Synthesia-level quality.
Public/client use is blocked until the V2 quality gate passes and Elli signs off.

## Run on GPU host

```bash
cd {package_dir.name}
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
FPS_AVATAR_V2_CONFIG="$PWD/docs/v2_config.json" \\
FPS_AVATAR_V2_SCORE_DIR="$PWD/scorecards" \\
FPS_AVATAR_V2_CONTACT_SHEET_DIR="$PWD/contact_sheets" \\
python worker/v2_quality_gate.py owned_gpu/final_public_candidate.mp4 --job-id {job_id}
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
{json.dumps(files, indent=2)}
"""
    (package_dir / "README_GPU_HANDOFF.md").write_text(readme)

    result = {
        "ok": True,
        "job_id": job_id,
        "package_dir": str(package_dir),
        "files": files,
        "zip": None,
        "public_release_allowed": False,
    }
    if args.zip:
        zip_path = package_dir.with_suffix(".zip")
        zip_dir(package_dir, zip_path)
        result["zip"] = str(zip_path)

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
