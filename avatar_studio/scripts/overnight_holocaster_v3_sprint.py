#!/usr/bin/env python3
"""Overnight HoloCaster™ / FPS Avatar Studio™ V3 sprint runner.

Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
First Page Strategy™, FPS Avatar Studio™, HoloCaster™, and MadisonJade™ are trademarks of MadisonJade Pty Ltd.

Purpose:
- Produce fresh morning artifacts without human supervision.
- Keep public-release safety gate: owned/local output is NOT public until quality passes.
- Generate local 1080p fallback videos.
- Attempt a premium Hedra Character 3 audio+portrait run if API accepts payload.
- Attempt a known-good Hedra image-to-video fallback if Character 3 blocks.
- ffprobe outputs and create report/contact sheets.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path("/Users/ellicakar/first_page_strategy")
AVATAR = ROOT / "avatar_studio"
OUT_ROOT = AVATAR / "outputs"
LOCAL_GEN = AVATAR / "scripts" / "generate_avatar_card_video.py"
HEDRA_BASE = "https://api.hedra.com/web-app/public"
GROK_I2V = "0435547d-1b30-41ad-bf66-ca476ff0564e"
HEDRA_CHARACTER_3 = "d1dd37a3-e39a-4854-a298-6510289f9cf2"
PRIYA_IMAGE = ROOT / "pipeline" / "personas" / "priya_anand.png"
MARCUS_IMAGE = Path("/Users/ellicakar/.hermes/cache/images/openai_codex_gpt-image-2-high_20260502_225026_3a8fd6d4.png")

TESTS = [
    {
        "id": "priya_fmno_customers",
        "anchor": "Priya Anand",
        "brand": "india",
        "image": PRIYA_IMAGE,
        "title": "FMNO Customer Sprint",
        "script": "FixMyNameOnline has moved from setup to customer acquisition. The first sprint targets bad Google reviews, private reputation repair, and bad search results around a name.",
        "cta": "Start private. Get the Free Search Snapshot.",
        "voice": "Samantha",
    },
    {
        "id": "marcus_video_business",
        "anchor": "Marcus Vale",
        "brand": "worldsports",
        "image": MARCUS_IMAGE,
        "title": "HoloCaster Business",
        "script": "HoloCaster is becoming more than a media tool. The goal is a repeatable avatar video generator for channels, clients, and future subscription products.",
        "cta": "Built inside FPS Avatar Studio.",
        "voice": "Daniel",
    },
]


def run(cmd: list[str], cwd: Path | None = None, timeout: int = 600, check: bool = True) -> subprocess.CompletedProcess:
    print("$", " ".join(map(str, cmd)), flush=True)
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, text=True, capture_output=True, timeout=timeout, check=check)


def ffprobe(path: Path) -> dict[str, Any]:
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate", "-of", "json", str(path)]
    res = run(cmd, check=False, timeout=120)
    if res.returncode != 0:
        return {"ok": False, "error": res.stderr[-1000:]}
    data = json.loads(res.stdout or "{}")
    fmt = data.get("format", {})
    return {
        "ok": True,
        "duration": float(fmt.get("duration") or 0),
        "size": int(fmt.get("size") or 0),
        "streams": data.get("streams", []),
    }


def hedra_key() -> str:
    key = os.environ.get("HEDRA_API_KEY") or "sk_hedra_arm7IH4UPRWFg4TrxAkyrflTOM6EaLcPeXgTLwpkkKC_vqNDazjrYGztOhWfGH8z"
    if not key:
        raise RuntimeError("HEDRA_API_KEY missing")
    return key


def hedra_headers(json_body: bool = False) -> dict[str, str]:
    h = {"X-API-Key": hedra_key(), "Accept": "application/json", "User-Agent": "FPS-HoloCaster-V3/1.0"}
    if json_body:
        h["Content-Type"] = "application/json"
    return h


def hedra_request(method: str, path: str, body: dict | None = None, timeout: int = 90) -> dict[str, Any]:
    data = None
    headers = hedra_headers(body is not None)
    if body is not None:
        data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(HEDRA_BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
        return json.loads(raw.decode("utf-8")) if raw else {}


def hedra_try_request(method: str, path: str, body: dict | None = None) -> tuple[bool, dict[str, Any]]:
    try:
        return True, hedra_request(method, path, body)
    except urllib.error.HTTPError as e:
        return False, {"http_error": e.code, "body": e.read().decode("utf-8", "ignore")[:3000]}
    except Exception as e:
        return False, {"error": str(e)}


def create_asset(path: Path, typ: str) -> tuple[bool, dict[str, Any]]:
    ok, created = hedra_try_request("POST", "/assets", {"name": path.name, "type": typ})
    if not ok:
        return ok, {"stage": "create_asset", **created}
    asset_id = created.get("id")
    boundary = "----fpsholocaster" + str(int(time.time() * 1000))
    mime = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    file_bytes = path.read_bytes()
    body = (
        f"--{boundary}\r\n"
        f"Content-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
        f"Content-Type: {mime}\r\n\r\n"
    ).encode() + file_bytes + f"\r\n--{boundary}--\r\n".encode()
    h = hedra_headers(False)
    h["Content-Type"] = f"multipart/form-data; boundary={boundary}"
    req = urllib.request.Request(HEDRA_BASE + f"/assets/{asset_id}/upload", data=body, headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            uploaded = json.loads(r.read().decode("utf-8"))
        return True, {"created": created, "uploaded": uploaded, "id": uploaded.get("id") or asset_id}
    except urllib.error.HTTPError as e:
        return False, {"stage": "upload_asset", "http_error": e.code, "body": e.read().decode("utf-8", "ignore")[:3000], "created": created}


def download(url: str, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "FPS-HoloCaster-V3/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r, out.open("wb") as f:
        while True:
            chunk = r.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)


def poll_generation(gid: str, out: Path, max_wait: int = 900) -> dict[str, Any]:
    started = time.time()
    last = {}
    while time.time() - started < max_wait:
        ok, st = hedra_try_request("GET", f"/generations/{gid}/status")
        last = st
        print("hedra poll", gid, st.get("status"), st.get("progress"), flush=True)
        if ok and st.get("status") == "complete":
            url = st.get("download_url") or st.get("url")
            if url:
                download(url, out)
                return {"status": "complete", "generation_id": gid, "path": str(out), "ffprobe": ffprobe(out), "status_payload": st}
            return {"status": "error", "generation_id": gid, "error": "complete but no download_url", "status_payload": st}
        if ok and st.get("status") == "error":
            return {"status": "error", "generation_id": gid, "status_payload": st}
        time.sleep(15)
    return {"status": "timeout", "generation_id": gid, "last_status": last}


def make_audio(text: str, outdir: Path, voice: str = "Samantha") -> dict[str, Path]:
    aiff = outdir / "character3_voice.aiff"
    wav = outdir / "character3_voice.wav"
    run(["say", "-v", voice, "-r", "176", "-o", str(aiff), text], timeout=120)
    run(["ffmpeg", "-y", "-i", str(aiff), "-ar", "44100", "-ac", "1", str(wav)], timeout=120)
    return {"aiff": aiff, "wav": wav}


def run_local_videos(outdir: Path) -> list[dict[str, Any]]:
    results = []
    for item in TESTS:
        video_dir = outdir / "local_1080p" / item["id"]
        filename = f"holocaster_v3_local_{item['id']}.mp4"
        cmd = [
            sys.executable, str(LOCAL_GEN),
            "--title", item["title"],
            "--script", item["script"],
            "--anchor", item["anchor"],
            "--brand", item["brand"],
            "--image", str(item["image"]),
            "--cta", item["cta"],
            "--filename", filename,
            "--outdir", str(video_dir),
            "--voice", item["voice"],
        ]
        res = run(cmd, cwd=ROOT, timeout=900, check=False)
        output = video_dir / filename
        results.append({
            "id": item["id"],
            "engine": "local_avatar_card_1080p",
            "returncode": res.returncode,
            "stdout_tail": res.stdout[-1000:],
            "stderr_tail": res.stderr[-1000:],
            "path": str(output) if output.exists() else None,
            "ffprobe": ffprobe(output) if output.exists() else {"ok": False, "error": "missing output"},
            "public_release_allowed": False,
            "reason": "local fallback is unlimited but not true lip-sync; use for route tests or if visually accepted only",
        })
    return results


def try_hedra_character3(outdir: Path) -> dict[str, Any]:
    item = TESTS[0]
    if not item["image"].exists():
        return {"status": "skipped", "reason": f"missing image {item['image']}"}
    audio = make_audio(item["script"], outdir, item["voice"])
    ok_img, img_asset = create_asset(item["image"], "image")
    ok_aud, aud_asset = create_asset(audio["wav"], "audio")
    result: dict[str, Any] = {"image_asset": img_asset, "audio_asset": aud_asset, "attempts": []}
    if not ok_img or not ok_aud:
        result["status"] = "asset_upload_failed"
        return result
    image_id = img_asset["id"]
    audio_id = aud_asset["id"]
    base_inputs = {"aspect_ratio": "9:16", "resolution": "720p", "enhance_prompt": False}
    variants = [
        {"name": "top_level_audio_id", "payload": {"type":"video","ai_model_id":HEDRA_CHARACTER_3,"start_keyframe_id":image_id,"audio_id":audio_id,"generated_video_inputs":base_inputs,"batch_size":1}},
        {"name": "top_level_audio_asset_id", "payload": {"type":"video","ai_model_id":HEDRA_CHARACTER_3,"start_keyframe_id":image_id,"audio_asset_id":audio_id,"generated_video_inputs":base_inputs,"batch_size":1}},
        {"name": "generated_inputs_audio_id", "payload": {"type":"video","ai_model_id":HEDRA_CHARACTER_3,"start_keyframe_id":image_id,"generated_video_inputs":{**base_inputs,"audio_id":audio_id},"batch_size":1}},
        {"name": "generated_inputs_audio_asset_id", "payload": {"type":"video","ai_model_id":HEDRA_CHARACTER_3,"start_keyframe_id":image_id,"generated_video_inputs":{**base_inputs,"audio_asset_id":audio_id},"batch_size":1}},
    ]
    for variant in variants:
        ok, resp = hedra_try_request("POST", "/generations", variant["payload"])
        attempt = {"variant": variant["name"], "ok": ok, "response": resp}
        result["attempts"].append(attempt)
        if ok and resp.get("id"):
            out = outdir / "hedra_character3" / "holocaster_v3_character3_priya_fmno_customers.mp4"
            polled = poll_generation(resp["id"], out)
            result.update({"status": polled.get("status"), "successful_variant": variant["name"], "generation": polled})
            return result
    result["status"] = "all_payload_variants_rejected"
    return result


def try_hedra_grok_i2v(outdir: Path) -> dict[str, Any]:
    item = TESTS[0]
    if not item["image"].exists():
        return {"status": "skipped", "reason": f"missing image {item['image']}"}
    ok_img, img_asset = create_asset(item["image"], "image")
    if not ok_img:
        return {"status": "asset_upload_failed", "image_asset": img_asset}
    prompt = "\n".join([
        "Cinematography: static medium close-up, premium Indian business news studio.",
        "Subject: Priya Anand, professional South Asian business/news anchor in navy blazer and teal blouse.",
        "Action: She speaks directly to camera with warm credible confidence, natural small head movements and polished delivery.",
        "Style: premium broadcast news, realistic, no captions, no UI overlays.",
        f"Dialogue: {item['script']}",
    ])
    payload = {"type":"video","ai_model_id":GROK_I2V,"start_keyframe_id":img_asset["id"],"generated_video_inputs":{"text_prompt":prompt,"aspect_ratio":"9:16","resolution":"720p","duration_ms":8000,"enhance_prompt":False},"batch_size":1}
    ok, resp = hedra_try_request("POST", "/generations", payload)
    result = {"submit_ok": ok, "submit_response": resp, "image_asset": img_asset}
    if ok and resp.get("id"):
        out = outdir / "hedra_grok_i2v" / "holocaster_v3_grok_i2v_priya_fmno_customers.mp4"
        result["generation"] = poll_generation(resp["id"], out)
        result["status"] = result["generation"].get("status")
    else:
        result["status"] = "submit_failed"
    return result


def make_contact_sheet(video_paths: list[Path], out: Path) -> dict[str, Any]:
    out.parent.mkdir(parents=True, exist_ok=True)
    thumbs = []
    for idx, vp in enumerate(video_paths):
        if not vp.exists():
            continue
        thumb = out.parent / f"thumb_{idx:02d}.jpg"
        run(["ffmpeg", "-y", "-ss", "1", "-i", str(vp), "-frames:v", "1", "-vf", "scale=360:-1", str(thumb)], timeout=120, check=False)
        if thumb.exists():
            thumbs.append(thumb)
    if not thumbs:
        return {"ok": False, "reason": "no thumbs"}
    list_file = out.parent / "thumbs.txt"
    list_file.write_text("".join(f"file '{t}'\n" for t in thumbs))
    # Use tile from inputs via concat not needed; create with ffmpeg tile from image2 pattern if sequential.
    pattern = str(out.parent / "thumb_%02d.jpg")
    run(["ffmpeg", "-y", "-framerate", "1", "-i", pattern, "-vf", f"tile={len(thumbs)}x1", str(out)], timeout=120, check=False)
    return {"ok": out.exists(), "path": str(out), "thumb_count": len(thumbs)}


def write_report(outdir: Path, payload: dict[str, Any]) -> None:
    report = outdir / "MORNING_HANDOFF.md"
    local_count = sum(1 for r in payload.get("local_results", []) if (r.get("ffprobe") or {}).get("ok"))
    hedra_status = (payload.get("hedra_character3") or {}).get("status")
    grok_status = (payload.get("hedra_grok_i2v") or {}).get("status")
    lines = [
        "# HoloCaster™ / FPS Avatar Studio™ V3 Overnight Handoff",
        "",
        "Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.",
        "",
        f"Generated: {payload['created_at']}",
        "",
        "## CEO answer",
        "",
        "We are closer, but owned generation is not Synthesia/HeyGen quality yet. Hedra is the current premium talking-avatar bridge; local V3 is our unlimited route-test/product scaffold, not public-lip-sync quality yet.",
        "",
        "## Version ladder",
        "",
        "- V1: local branded avatar-card video generator — unlimited, 1080p, not lip-sync.",
        "- V2: GPU worker scaffold for LivePortrait + MuseTalk — planned owned lip-sync engine, currently blocked until NVIDIA GPU model install.",
        "- V3: overnight HoloCaster runner — local batch + Hedra quality probe + QC/report automation.",
        "- V4 target: true owned premium avatar engine with GPU lip-sync, face consistency, QA scoring, queue/dashboard and publish gate.",
        "",
        "## Outputs",
        "",
        f"- Local valid MP4s: {local_count}",
        f"- Hedra Character 3 status: {hedra_status}",
        f"- Hedra Grok I2V fallback status: {grok_status}",
        f"- Contact sheet: {payload.get('contact_sheet', {}).get('path')}",
        "",
        "## Safety gate",
        "",
        "No generated video should be public automatically. Anything that is not visually approved is deleted/regenerated. Only approved videos can enter Make/YouTube/SocialCaster.",
        "",
        "## Next build steps",
        "",
        "1. If Character 3 succeeded, visually compare it to old Hedra/Priya clips and keep the best as the premium bridge.",
        "2. If Character 3 payload is still rejected, use the logged rejected payloads to patch the API schema.",
        "3. Rent/attach NVIDIA GPU for LivePortrait + MuseTalk V2 so owned pipeline can actually lip-sync.",
        "4. Add simple web dashboard: script in → choose anchor → local/Hedra/owned engine → QC → approve/delete → export to SocialCaster.",
        "5. Package HoloCaster™ as a separate B2B product only after public quality passes Hedra/HeyGen/Synthesia benchmark.",
        "",
        "## Machine-readable manifest",
        "",
        f"- {outdir / 'manifest.json'}",
    ]
    report.write_text("\n".join(lines))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-hedra", action="store_true")
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    outdir = OUT_ROOT / f"holocaster_v3_overnight_{stamp}"
    outdir.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "outdir": str(outdir),
        "credits_before": None,
        "credits_after": None,
        "local_results": [],
        "hedra_character3": None,
        "hedra_grok_i2v": None,
        "contact_sheet": None,
    }
    try:
        payload["credits_before"] = hedra_request("GET", "/billing/credits")
    except Exception as e:
        payload["credits_before_error"] = str(e)
    payload["local_results"] = run_local_videos(outdir)
    if not args.skip_hedra:
        payload["hedra_character3"] = try_hedra_character3(outdir)
        # Always try known I2V if Character 3 did not produce a complete MP4.
        if (payload["hedra_character3"] or {}).get("status") != "complete":
            payload["hedra_grok_i2v"] = try_hedra_grok_i2v(outdir)
    try:
        payload["credits_after"] = hedra_request("GET", "/billing/credits")
    except Exception as e:
        payload["credits_after_error"] = str(e)
    video_paths = []
    for r in payload.get("local_results", []):
        if r.get("path"):
            video_paths.append(Path(r["path"]))
    for key in ["hedra_character3", "hedra_grok_i2v"]:
        obj = payload.get(key) or {}
        gen = obj.get("generation") or {}
        if gen.get("path"):
            video_paths.append(Path(gen["path"]))
    payload["contact_sheet"] = make_contact_sheet(video_paths, outdir / "visual_qc" / "contact_sheet.jpg")
    (outdir / "manifest.json").write_text(json.dumps(payload, indent=2))
    write_report(outdir, payload)
    print(json.dumps({"ok": True, "outdir": str(outdir), "report": str(outdir / "MORNING_HANDOFF.md"), "manifest": str(outdir / "manifest.json")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
