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
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

try:
    from PIL import Image
except Exception:  # pragma: no cover - quality gate still works without PIL metadata-only mode
    Image = None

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


def audio_quality(candidate_video: Path, has_candidate_audio: bool) -> Dict[str, Any]:
    """Measure basic audio health with ffmpeg's built-in volumedetect filter.

    This dependency-light guard catches common overnight-render regressions before
    human review: missing/near-silent voice tracks, over-hot mixes, and clipped AAC
    exports. It is not a full LUFS mastering pass, but it gives objective audio
    thresholds inside every V2 scorecard.
    """
    result: Dict[str, Any] = {
        "checked": False,
        "passed": True,
        "filter": "volumedetect",
        "mean_volume_db": None,
        "max_volume_db": None,
        "issues": [],
        "thresholds": {
            "too_quiet_mean_volume_db_below": -35.0,
            "very_loud_mean_volume_db_above": -8.0,
            "clipping_risk_max_volume_db_above": -0.1,
        },
    }
    if not has_candidate_audio:
        result["issues"].append("missing_audio_stream")
        result["passed"] = False
        return result
    try:
        proc = subprocess.run(
            [
                tool_path("ffmpeg"), "-hide_banner", "-nostats", "-i", str(candidate_video),
                "-vn", "-af", "volumedetect", "-f", "null", "-",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
        combined = f"{proc.stdout}\n{proc.stderr}"
        mean_match = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", combined)
        max_match = re.search(r"max_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", combined)
        if mean_match:
            result["mean_volume_db"] = float(mean_match.group(1))
        if max_match:
            result["max_volume_db"] = float(max_match.group(1))
        result["checked"] = bool(mean_match or max_match)
        if not result["checked"]:
            result["issues"].append("volumedetect_metrics_unavailable")
            return result
    except Exception as exc:
        result["issues"].append(f"audio_quality_check_error:{exc}")
        return result

    mean_db = result["mean_volume_db"]
    max_db = result["max_volume_db"]
    if mean_db is not None and mean_db < result["thresholds"]["too_quiet_mean_volume_db_below"]:
        result["issues"].append(f"audio_too_quiet_mean_volume:{mean_db}dB")
        result["passed"] = False
    if mean_db is not None and mean_db > result["thresholds"]["very_loud_mean_volume_db_above"]:
        result["issues"].append(f"audio_mean_volume_very_loud:{mean_db}dB")
        result["passed"] = False
    if max_db is not None and max_db > result["thresholds"]["clipping_risk_max_volume_db_above"]:
        result["issues"].append(f"audio_clipping_risk_max_volume:{max_db}dB")
        result["passed"] = False
    return result


def resolve_manifest(candidate_video: Path, supplied: Optional[Path]) -> Optional[Path]:
    """Find a local render manifest for generator-specific visual checks."""
    if supplied:
        return supplied if supplied.exists() else None
    sibling = candidate_video.parent / "manifest.json"
    return sibling if sibling.exists() else None


def load_manifest(path: Optional[Path]) -> Dict[str, Any]:
    if not path:
        return {}
    try:
        data = json.loads(path.read_text())
        data["manifest_path"] = str(path)
        return data
    except Exception as exc:
        return {"manifest_error": str(exc), "manifest_path": str(path)}


def _scaled_box(box: Tuple[int, int, int, int], width: int, height: int) -> Tuple[int, int, int, int]:
    """Scale a 1080x1920 design-space box into the candidate video's resolution."""
    sx = width / 1080 if width else 1
    sy = height / 1920 if height else 1
    return (int(box[0] * sx), int(box[1] * sy), int(box[2] * sx), int(box[3] * sy))


def _intersects(a: Tuple[int, int, int, int], b: Tuple[int, int, int, int]) -> bool:
    return max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])


def _nontransparent_bbox(path: Path) -> Optional[Tuple[int, int, int, int]]:
    if Image is None:
        return None
    img = Image.open(path).convert("RGBA")
    return img.getchannel("A").getbbox()


def caption_visual_safety(manifest: Dict[str, Any], width: int, height: int) -> Dict[str, Any]:
    """Check burned-caption overlays against avatar/logo/CTA safe zones.

    This catches obvious engineering regressions where local fallback captions cover
    the face card, top brand mark, CTA/footer, or Shorts UI gutters before a human
    reviewer ever sees the clip. It is not a replacement for human visual QC.
    """
    overlays = manifest.get("caption_overlay_files") or []
    result: Dict[str, Any] = {
        "checked": False,
        "passed": True,
        "caption_burn_method": manifest.get("caption_burn_method"),
        "overlay_count": len(overlays),
        "issues": [],
        "overlay_bboxes": [],
        "safe_zones": {},
    }
    if not overlays:
        result["issues"].append("no_caption_overlay_files_in_manifest")
        return result
    if Image is None:
        result["issues"].append("pillow_unavailable_for_overlay_bbox_check")
        return result

    zones = {
        "top_brand_header": _scaled_box((0, 0, 1080, 190), width, height),
        "presenter_picture_card": _scaled_box((170, 220, 910, 960), width, height),
        "bottom_cta_footer": _scaled_box((0, 1680, 1080, 1920), width, height),
        "shorts_ui_left_gutter": _scaled_box((0, 0, 56, 1920), width, height),
        "shorts_ui_right_gutter": _scaled_box((1024, 0, 1080, 1920), width, height),
    }
    preferred_caption_band = _scaled_box((70, 1280, 1010, 1680), width, height)
    result["safe_zones"] = {**zones, "preferred_caption_band": preferred_caption_band}
    result["checked"] = True

    candidate_dir = Path(manifest.get("manifest_path", ".")).parent
    for item in overlays:
        path = Path(item)
        if not path.is_absolute() and not path.exists():
            path = candidate_dir / path
        if not path.exists():
            result["issues"].append(f"missing_caption_overlay:{item}")
            result["passed"] = False
            continue
        bbox = _nontransparent_bbox(path)
        result["overlay_bboxes"].append({"file": str(path), "bbox": bbox})
        if not bbox:
            result["issues"].append(f"empty_caption_overlay:{path}")
            result["passed"] = False
            continue
        if not _intersects(bbox, preferred_caption_band):
            result["issues"].append(f"caption_outside_preferred_band:{path.name}:{bbox}")
            result["passed"] = False
        for zone_name, zone in zones.items():
            if _intersects(bbox, zone):
                result["issues"].append(f"caption_overlaps_{zone_name}:{path.name}:{bbox}")
                result["passed"] = False
    return result


def refresh_qc_rollup(stem: str, limit: int) -> Dict[str, Any]:
    """Refresh the latest QC rollup after writing a scorecard.

    Keeping this optional but first-class makes every unattended V2 gate run leave
    Elli/Ava with one current review queue, instead of forcing manual aggregation
    across scattered scorecard JSON files.
    """
    rollup_script = ROOT / "avatar_studio" / "v2" / "scripts" / "generate_qc_rollup.py"
    if not rollup_script.exists():
        return {"attempted": False, "error": f"missing_rollup_script:{rollup_script}"}
    proc = subprocess.run(
        [sys.executable, str(rollup_script), "--stem", stem, "--limit", str(limit)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    result: Dict[str, Any] = {
        "attempted": True,
        "returncode": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }
    try:
        parsed = json.loads(proc.stdout)
        result.update(parsed)
    except Exception:
        pass
    if proc.returncode != 0:
        result["error"] = "qc_rollup_refresh_failed"
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description="FPS Avatar Studio V2 quality gate")
    ap.add_argument("candidate_video", type=Path)
    ap.add_argument("--baseline", type=Path, default=None)
    ap.add_argument("--job-id", default=None)
    ap.add_argument("--human-score", type=float, default=None, help="0-100 human visual QC score after review")
    ap.add_argument("--human-signed-off-by", default=None)
    ap.add_argument("--allow-lower-res-internal", action="store_true")
    ap.add_argument("--skip-contact-sheet", action="store_true", help="Do not write the default visual QC contact sheet")
    ap.add_argument("--manifest", type=Path, default=None, help="Optional generator manifest.json for caption/logo safe-area checks")
    ap.add_argument("--refresh-rollup", action="store_true", help="Refresh the V2 QC rollup after writing this scorecard")
    ap.add_argument("--rollup-limit", type=int, default=12, help="Number of latest unique candidates to include when --refresh-rollup is used")
    ap.add_argument("--rollup-stem", default=None, help="Optional QC rollup filename stem; default is latest_v2_qc_rollup")
    args = ap.parse_args()

    config = json.loads(CONFIG.read_text())
    meta = ffprobe(args.candidate_video)
    tech = technical_score(meta, require_full_hd=not args.allow_lower_res_internal)
    audio = audio_quality(args.candidate_video, tech["has_audio"])
    manifest_path = resolve_manifest(args.candidate_video, args.manifest)
    manifest = load_manifest(manifest_path)
    visual_safety = caption_visual_safety(manifest, tech["width"], tech["height"])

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
    if visual_safety.get("checked") and not visual_safety.get("passed"):
        hard_fails.append("caption_visual_safety_failed")
    if audio.get("checked") and not audio.get("passed"):
        hard_fails.append("audio_quality_failed")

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
        "manifest": str(manifest_path) if manifest_path else None,
        "technical": tech,
        "audio_quality": audio,
        "visual_safety": visual_safety,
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
    rollup_result = None
    if args.refresh_rollup:
        rollup_result = refresh_qc_rollup(args.rollup_stem or "latest_v2_qc_rollup", args.rollup_limit)
    response = {"scorecard": str(out), **scorecard}
    if rollup_result is not None:
        response["qc_rollup_refresh"] = rollup_result
    print(json.dumps(response, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
