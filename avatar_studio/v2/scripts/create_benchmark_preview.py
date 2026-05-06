#!/usr/bin/env python3
"""Create side-by-side benchmark preview for FPS Avatar Studio V2.

Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
First Page Strategy™, FPS Avatar Studio™, FPS World Sports™, and MadisonJade™ are trademarks of MadisonJade Pty Ltd.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path("/Users/ellicakar/first_page_strategy")
BENCH = ROOT / "avatar_studio" / "v2" / "benchmarks"


def main() -> None:
    ap = argparse.ArgumentParser(description="Create side-by-side avatar benchmark preview")
    ap.add_argument("--left", required=True, type=Path, help="Baseline/Hedra video")
    ap.add_argument("--right", required=True, type=Path, help="Candidate/local/owned video")
    ap.add_argument("--left-label", default="HEDRA BASELINE")
    ap.add_argument("--right-label", default="FPS V2 CANDIDATE")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    BENCH.mkdir(parents=True, exist_ok=True)
    out = Path(args.out) if args.out else BENCH / f"benchmark_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
    vf = (
        "[0:v]scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2,setsar=1[left];"
        "[1:v]scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2,setsar=1[right];"
        "[left][right]hstack=inputs=2,format=yuv420p[v]"
    )
    cmd = [
        "/opt/homebrew/bin/ffmpeg", "-y",
        "-i", str(args.left), "-i", str(args.right),
        "-filter_complex", vf,
        "-map", "[v]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(out),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    manifest = {"benchmark": str(out), "left": str(args.left), "right": str(args.right), "left_label": args.left_label, "right_label": args.right_label}
    (out.with_suffix(".json")).write_text(json.dumps(manifest, indent=2))
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
