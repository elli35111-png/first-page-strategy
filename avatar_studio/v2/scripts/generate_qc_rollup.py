#!/usr/bin/env python3
"""Generate a compact HoloCaster™ / FPS Avatar Studio™ V2 QC review rollup.

This aggregates V2 scorecards into one human-review queue so overnight renders do
not scatter across JSON files. It is deliberately conservative: any public Make
route prefix is flagged, and public/client readiness is still blocked unless the
underlying V2 gate has human signoff and passes all hard gates.

Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
First Page Strategy™, HoloCaster™, FPS Avatar Studio™, FixMyNameOnline™, and
MadisonJade™ are trademarks of MadisonJade Pty Ltd.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple

ROOT = Path("/Users/ellicakar/first_page_strategy")
AVATAR_ROOT = ROOT / "avatar_studio"
DEFAULT_SCORE_DIR = AVATAR_ROOT / "v2" / "scorecards"
DEFAULT_OUT_DIR = AVATAR_ROOT / "v2" / "qc_rollups"
LATEST_POINTER_MD = AVATAR_ROOT / "latest_v2_qc_rollup.md"
LATEST_POINTER_JSON = AVATAR_ROOT / "latest_v2_qc_rollup.json"
PUBLIC_ROUTE_PREFIXES = ("fps_tv_", "fps_india_", "fps_brasil_", "fpa_")
SAFE_REVIEW_PREFIXES = ("draft_", "smoke_", "test_")


def load_scorecards(score_dir: Path) -> List[Tuple[Path, Dict[str, Any]]]:
    cards: List[Tuple[Path, Dict[str, Any]]] = []
    for path in sorted(score_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            cards.append((path, json.loads(path.read_text(encoding="utf-8"))))
        except Exception as exc:
            cards.append((path, {"scorecard_parse_error": str(exc)}))
    return cards


def is_public_route_name(candidate_video: str) -> bool:
    return Path(candidate_video).name.lower().startswith(PUBLIC_ROUTE_PREFIXES)


def is_safe_review_name(candidate_video: str) -> bool:
    return Path(candidate_video).name.lower().startswith(SAFE_REVIEW_PREFIXES)


def issues_for(card: Dict[str, Any]) -> List[str]:
    issues: List[str] = []
    issues.extend(card.get("hard_fails") or [])
    audio = card.get("audio_quality") or {}
    issues.extend(audio.get("issues") or [])
    visual = card.get("visual_safety") or {}
    issues.extend(visual.get("issues") or [])
    if card.get("scorecard_parse_error"):
        issues.append(f"scorecard_parse_error:{card['scorecard_parse_error']}")
    candidate = card.get("candidate_video") or ""
    if candidate and is_public_route_name(candidate):
        issues.append("unsafe_public_make_route_prefix")
    if candidate and not is_safe_review_name(candidate) and not is_public_route_name(candidate):
        issues.append("nonstandard_review_prefix")
    return issues


def summarize(path: Path, card: Dict[str, Any]) -> Dict[str, Any]:
    candidate = card.get("candidate_video") or ""
    technical = card.get("technical") or {}
    audio = card.get("audio_quality") or {}
    visual = card.get("visual_safety") or {}
    route_public = is_public_route_name(candidate)
    safe_review = is_safe_review_name(candidate)
    issue_list = issues_for(card)
    return {
        "scorecard": str(path),
        "created_at": card.get("created_at"),
        "job_id": card.get("job_id"),
        "candidate_video": candidate,
        "candidate_filename": Path(candidate).name if candidate else None,
        "contact_sheet": card.get("contact_sheet"),
        "manifest": card.get("manifest"),
        "duration_seconds": technical.get("duration"),
        "resolution": f"{technical.get('width')}x{technical.get('height')}" if technical.get("width") and technical.get("height") else None,
        "technical_checks": technical.get("checks") or {},
        "audio_mean_volume_db": audio.get("mean_volume_db"),
        "audio_max_volume_db": audio.get("max_volume_db"),
        "audio_passed": audio.get("passed"),
        "visual_safety_checked": visual.get("checked"),
        "visual_safety_passed": visual.get("passed"),
        "caption_burn_method": visual.get("caption_burn_method"),
        "composite_score": card.get("composite_score"),
        "passes_public_gate": bool(card.get("passes_public_gate")),
        "passes_client_gate": bool(card.get("passes_client_gate")),
        "verdict": card.get("verdict"),
        "route_prefix_safety": {
            "public_route_prefix_detected": route_public,
            "safe_review_prefix_detected": safe_review,
            "status": "BLOCK" if route_public else ("OK_REVIEW_ONLY" if safe_review else "WARN_NONSTANDARD_REVIEW_NAME"),
        },
        "issues": issue_list,
        "review_queue_status": "READY_FOR_HUMAN_REVIEW" if not route_public and audio.get("passed") and (visual.get("passed") or not visual.get("checked")) else "ENGINEERING_FIX_REQUIRED",
    }


def latest_unique(rows: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    unique: List[Dict[str, Any]] = []
    for row in rows:
        key = row.get("candidate_video") or row.get("job_id") or row.get("scorecard")
        if key in seen:
            continue
        seen.add(key)
        unique.append(row)
    return unique


def write_markdown(report: Dict[str, Any], out_md: Path) -> None:
    lines = [
        "# HoloCaster™ / FPS Avatar Studio™ V2 QC Rollup",
        "",
        f"Generated: {report['generated_at']}",
        f"Scorecards scanned: {report['scorecards_scanned']}",
        f"Candidates shown: {len(report['candidates'])}",
        "",
        "## Summary",
        f"- Engineering-fix required: {report['summary']['engineering_fix_required']}",
        f"- Ready for human review: {report['summary']['ready_for_human_review']}",
        f"- Unsafe public route filename flags: {report['summary']['unsafe_public_route_prefix_flags']}",
        f"- Public gate passed: {report['summary']['public_gate_passed']} (should stay 0 unless human QC has signed off)",
        "",
        "## Candidate queue",
    ]
    for idx, row in enumerate(report["candidates"], start=1):
        lines.extend([
            "",
            f"### {idx}. {row.get('candidate_filename') or row.get('job_id') or 'unknown'}",
            f"- Status: `{row['review_queue_status']}`",
            f"- Route safety: `{row['route_prefix_safety']['status']}`",
            f"- Verdict: `{row.get('verdict')}`",
            f"- Composite score: `{row.get('composite_score')}`",
            f"- Duration/resolution: `{row.get('duration_seconds')}` sec / `{row.get('resolution')}`",
            f"- Audio: mean `{row.get('audio_mean_volume_db')}` dB, max `{row.get('audio_max_volume_db')}` dB, passed `{row.get('audio_passed')}`",
            f"- Visual safety: checked `{row.get('visual_safety_checked')}`, passed `{row.get('visual_safety_passed')}`, captions `{row.get('caption_burn_method')}`",
            f"- Candidate: `{row.get('candidate_video')}`",
            f"- Contact sheet: `{row.get('contact_sheet')}`",
            f"- Scorecard: `{row.get('scorecard')}`",
        ])
        if row.get("issues"):
            lines.append("- Issues:")
            for issue in row["issues"][:20]:
                lines.append(f"  - `{issue}`")
        else:
            lines.append("- Issues: none from automated checks")
    lines.extend([
        "",
        "## Honest quality status",
        "Automated technical/audio/visual-safety checks are not a Synthesia/HeyGen/Hedra quality proof. Public use remains blocked until human visual QC confirms no identity, face, mouth, lip-sync, logo, or brand-safety defects.",
    ])
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_latest_pointer(report: Dict[str, Any], out_json: Path, out_md: Path) -> Dict[str, str]:
    """Write a stable morning-handoff pointer to the newest QC rollup.

    Cron runs can create timestamped or smoke-specific rollups, which is useful for
    history but painful for Elli/Ava at wake-up. These stable files are intentionally
    tiny and contain paths to the current full JSON/Markdown queue plus the headline
    counts, so the first review click is always predictable.
    """
    pointer = {
        "generated_at": report["generated_at"],
        "latest_rollup_json": str(out_json),
        "latest_rollup_markdown": str(out_md),
        "summary": report["summary"],
        "scorecards_scanned": report["scorecards_scanned"],
        "candidates_shown": len(report["candidates"]),
        "honest_quality_status": "Automated QC rollup only; public/client use remains blocked until human visual QC and V2 quality gates pass.",
    }
    LATEST_POINTER_JSON.write_text(json.dumps(pointer, indent=2, ensure_ascii=False), encoding="utf-8")

    summary = report["summary"]
    lines = [
        "# Latest HoloCaster™ / FPS Avatar Studio™ V2 QC Rollup",
        "",
        f"Generated: {report['generated_at']}",
        "",
        "## Open first",
        f"- Markdown queue: `{out_md}`",
        f"- JSON queue: `{out_json}`",
        "",
        "## Headline counts",
        f"- Engineering-fix required: {summary['engineering_fix_required']}",
        f"- Ready for human review: {summary['ready_for_human_review']}",
        f"- Unsafe public route filename flags: {summary['unsafe_public_route_prefix_flags']}",
        f"- Public gate passed: {summary['public_gate_passed']}",
        f"- Client gate passed: {summary['client_gate_passed']}",
        "",
        "## Honest quality status",
        "This is an automated review pointer, not a Synthesia/HeyGen/Hedra quality proof. Public/client use remains blocked until human visual QC confirms no identity, face, mouth, lip-sync, logo, or brand-safety defects.",
    ]
    LATEST_POINTER_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"latest_pointer_json": str(LATEST_POINTER_JSON), "latest_pointer_markdown": str(LATEST_POINTER_MD)}


def main() -> None:
    ap = argparse.ArgumentParser(description="Aggregate V2 scorecards into a QC review rollup")
    ap.add_argument("--score-dir", type=Path, default=DEFAULT_SCORE_DIR)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--limit", type=int, default=12)
    ap.add_argument("--stem", default=None, help="Optional fixed output filename stem; default uses UTC timestamp")
    ap.add_argument("--no-latest-pointer", action="store_true", help="Do not refresh avatar_studio/latest_v2_qc_rollup.* handoff pointer files")
    args = ap.parse_args()

    loaded = load_scorecards(args.score_dir)
    rows = latest_unique(summarize(path, card) for path, card in loaded)[: args.limit]
    summary = {
        "engineering_fix_required": sum(1 for row in rows if row["review_queue_status"] == "ENGINEERING_FIX_REQUIRED"),
        "ready_for_human_review": sum(1 for row in rows if row["review_queue_status"] == "READY_FOR_HUMAN_REVIEW"),
        "unsafe_public_route_prefix_flags": sum(1 for row in rows if row["route_prefix_safety"]["public_route_prefix_detected"]),
        "public_gate_passed": sum(1 for row in rows if row["passes_public_gate"]),
        "client_gate_passed": sum(1 for row in rows if row["passes_client_gate"]),
    }
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "score_dir": str(args.score_dir),
        "scorecards_scanned": len(loaded),
        "summary": summary,
        "candidates": rows,
    }

    args.out_dir.mkdir(parents=True, exist_ok=True)
    stem = args.stem or f"qc_rollup_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    out_json = args.out_dir / f"{stem}.json"
    out_md = args.out_dir / f"{stem}.md"
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(report, out_md)
    latest_pointer = None if args.no_latest_pointer else write_latest_pointer(report, out_json, out_md)
    print(json.dumps({"json": str(out_json), "markdown": str(out_md), "latest_pointer": latest_pointer, "summary": summary}, indent=2))


if __name__ == "__main__":
    main()
