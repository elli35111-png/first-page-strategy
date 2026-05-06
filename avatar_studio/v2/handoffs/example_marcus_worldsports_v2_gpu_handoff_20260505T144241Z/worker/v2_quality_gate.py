#!/usr/bin/env python3
"""FPS Avatar Studio™ V2 quality gate.

Scores a candidate video against the V2 public-use policy. This script is a
strict gate: metadata checks can pass automatically, but public readiness still
requires human visual signoff for Synthesia/HeyGen/Hedra-level quality.

Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
First Page Strategy™, FPS Avatar Studio™, FPS World Sports™, and MadisonJade™ are trademarks of MadisonJade Pty Ltd.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

ROOT = Path("/Users/ellicakar/first_page_strategy")
CONFIG = Path(os.environ.get("FPS_AVATAR_V2_CONFIG", ROOT / "avatar_studio" / "v2" / "config" / "v2_config.json"))
SCORE_DIR = Path(os.environ.get("FPS_AVATAR_V2_SCORE_DIR", ROOT / "avatar_studio" / "v2" / "scorecards"))
CONTACT_SHEET_DIR = Path(os.environ.get("FPS_AVATAR_V2_CONTACT_SHEET_DIR", ROOT / "avatar_studio" / "v2" / "contact_sheets"))


def tool_path(name: str) -> str:
    """Resolve ffmpeg/ffprobe across Elli's Mac and rented GPU hosts."""
    found = shutil.which(name)
    if found:
        return found
    for candidate in (f"/opt/homebrew/bin/{name}", f"/usr/local/bin/{name}", f"/usr/bin/{name}"):
        if Path(candidate).exists():
            return candidate
    raise SystemExit(f"{name} not found; install ffmpeg before running the V2 quality gate")


def ffprobe(path: Path) -> Dict[str, Any]:
    raw = subprocess.check_output([
        tool_path("ffprobe"), "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate",
        "-of", "json", str(path)
    ], text=True)
    return json.loads(raw)


def create_contact_sheet(video: Path, out: Path) -> None:
    """Create a deterministic visual QC sheet so technical-pass videos are never blind-approved."""
    out.parent.mkdir(parents=True, exist_ok=True)
    vf = "fps=1/1,scale=216:384:force_original_aspect_ratio=decrease,pad=216:384:(ow-iw)/2:(oh-ih)/2,tile=5x2"
    subprocess.run([
        tool_path("ffmpeg"), "-y", "-i", str(video), "-frames:v", "1", "-vf", vf, str(out)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def has_audio(meta: Dict[str, Any]) -> bool:
    return any(s.get("codec_type") == "audio" for s in meta.get("streams", []))


def video_stream(meta: Dict[str, Any]) -> Dict[str, Any]:
    return next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), {})


def technical_score(meta: Dict[str, Any], require_full_hd: bool = True) -> Dict[str, Any]:
    v = video_stream(meta)
    duration = float(meta.get("format", {}).get("duration", 0) or 0)
    width = int(v.get("width") or 0)
    height = int(v.get("height") or 0)
    audio = has_audio(meta)
    score = 0
    checks = {}

    checks["valid_duration"] = 5 <= duration <= 180
    checks["has_audio"] = audio
    checks["vertical_or_landscape"] = (width, height) in {(1080, 1920), (1920, 1080), (480, 848), (720, 1280), (1080, 1080)} or height > width
    checks["full_hd_preferred"] = (width >= 1080 and height >= 1080) if require_full_hd else True

    weights = {"valid_duration": 20, "has_audio": 20, "vertical_or_landscape": 15, "full_hd_preferred": 10}
    for name, ok in checks.items():
        if ok:
            score += weights[name]

    return {"score": score, "max_score": sum(weights.values()), "checks": checks, "duration": duration, "width": width, "height": height, "has_audio": audio}


def main() -> None:
    ap = argparse.ArgumentParser(description="FPS Avatar Studio V2 quality gate")
    ap.add_argument("candidate_video", type=Path)
    ap.add_argument("--baseline", type=Path, default=None)
    ap.add_argument("--job-id", default=None)
    ap.add_argument("--human-score", type=float, default=None, help="0-100 human visual QC score after review")
    ap.add_argument("--human-signed-off-by", default=None)
    ap.add_argument("--allow-lower-res-internal", action="store_true")
    ap.add_argument("--skip-contact-sheet", action="store_true", help="Do not write the default visual QC contact sheet")
    args = ap.parse_args()

    config = json.loads(CONFIG.read_text())
    meta = ffprobe(args.candidate_video)
    tech = technical_score(meta, require_full_hd=not args.allow_lower_res_internal)

    human_score = args.human_score
    composite = tech["score"]
    max_score = tech["max_score"]
    if human_score is not None:
        composite = round((tech["score"] / tech["max_score"] * 35) + (human_score * 0.65), 2)
        max_score = 100
    else:
        composite = round(tech["score"] / tech["max_score"] * 65, 2)
        max_score = 100

    hard_fails = []
    if not tech["checks"]["has_audio"]:
        hard_fails.append("missing_audio")
    if not tech["checks"]["valid_duration"]:
        hard_fails.append("invalid_duration")
    if not args.human_signed_off_by:
        hard_fails.append("missing_human_visual_signoff")
    if human_score is None:
        hard_fails.append("missing_human_quality_score")

    public_min = config["public_use_gate"]["minimum_score"]
    client_min = config["client_product_gate"]["minimum_score"]
    passes_public = composite >= public_min and not hard_fails
    passes_client = composite >= client_min and not hard_fails

    name = args.job_id or args.candidate_video.stem
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    contact_sheet = None
    if not args.skip_contact_sheet:
        contact_sheet_path = CONTACT_SHEET_DIR / f"{name}_{stamp}_contact_sheet.jpg"
        create_contact_sheet(args.candidate_video, contact_sheet_path)
        contact_sheet = str(contact_sheet_path)

    scorecard = {
        "job_id": args.job_id,
        "candidate_video": str(args.candidate_video),
        "baseline": str(args.baseline) if args.baseline else None,
        "created_at": datetime.now().isoformat(),
        "contact_sheet": contact_sheet,
        "technical": tech,
        "human_score": human_score,
        "human_signed_off_by": args.human_signed_off_by,
        "composite_score": composite,
        "hard_fails": hard_fails,
        "passes_public_gate": passes_public,
        "passes_client_gate": passes_client,
        "verdict": "passed_public_gate" if passes_public else "blocked_not_synthesia_heygen_ready",
        "note": "Public use requires human visual signoff and no mouth/identity/lip-sync artifacts. This gate intentionally blocks until reviewed.",
    }
    SCORE_DIR.mkdir(parents=True, exist_ok=True)
    out = SCORE_DIR / f"{name}_{stamp}_scorecard.json"
    out.write_text(json.dumps(scorecard, indent=2, ensure_ascii=False))
    print(json.dumps({"scorecard": str(out), **scorecard}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
