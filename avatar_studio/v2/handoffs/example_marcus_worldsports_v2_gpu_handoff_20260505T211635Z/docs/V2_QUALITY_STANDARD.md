# FPS Avatar Studio™ V2 — Synthesia/HeyGen Quality Build Standard

Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
First Page Strategy™, FPS Avatar Studio™, FPS World Sports™, and MadisonJade™ are trademarks of MadisonJade Pty Ltd.

## CEO requirement

Do not use FPS Avatar Studio™ V2 publicly until it is close to Synthesia / HeyGen / Hedra quality.

V1 local avatar-card videos are useful as an unlimited fallback and routing tool, but they are not the public product standard.

V2 target:
- realistic talking avatar
- stable identity
- accurate lip sync
- natural eye contact
- low artifact mouth region
- premium audio
- premium 9:16/16:9 export
- repeatable render job system
- QC gate before publish

## V2 architecture

### Layer 0 — asset intake
Inputs:
- source portrait image
- approved script
- voice/audio
- brand kit
- output format
- consent metadata

### Layer 1 — premium avatar source
Short-term:
- Hedra API is the quality baseline and production fallback.

Owned-engine target:
- LivePortrait for head motion / expression transfer.
- MuseTalk v1.5 for mouth/lip sync.
- optional Real-ESRGAN / ffmpeg sharpen/denoise/upscale post.
- optional ElevenLabs / high-quality TTS.

### Layer 2 — video postproduction
- frame stabilization
- deflicker
- audio loudness normalization
- captions/subtitles optional
- lower-third/title/CTA optional
- brand-safe export profiles

### Layer 3 — quality gate
Every render gets a scorecard.

It must pass:
- identity preservation
- lip-sync quality
- mouth artifact check
- visual quality
- temporal consistency
- audio quality
- branding/export check
- human visual signoff

### Layer 4 — publish handoff
Only if score >= public threshold:
- SocialCaster handoff manifest
- Riley Cross queue eligibility
- YouTube/Shorts upload eligibility

## Release gates

### Gate A — internal preview
Allowed only for internal review.
Minimum score: 70/100

### Gate B — FPS channel public use
Allowed for FPS/FPA channels.
Minimum score: 88/100
No visible mouth artifacts.
No major identity drift.
No audio desync.
Human signoff required.

### Gate C — client/commercial product
Allowed for paid client/agency product.
Minimum score: 92/100
License audit green.
Consent packet present.
Human signoff required.

## Current status

V2 is not public-ready yet.

What exists now:
- Hedra-quality hosted path works.
- V1 local unlimited avatar-card path works.
- V2 scaffold now defines the quality gate and render job system.

Next technical step:
Run GPU tests for LivePortrait + MuseTalk against Marcus/Priya/Hedra benchmark videos.

## Decision

Until V2 clears Gate B, FPS public broadcasts should use:
1. Hedra outputs where quality matters.
2. V1 local fallback only for internal tests, route tests, or lower-risk branded explainers.
