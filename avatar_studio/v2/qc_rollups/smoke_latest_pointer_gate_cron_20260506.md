# HoloCaster™ / FPS Avatar Studio™ V2 QC Rollup

Generated: 2026-05-05T20:26:57.985165Z
Scorecards scanned: 9
Candidates shown: 5

## Summary
- Engineering-fix required: 4
- Ready for human review: 1
- Unsafe public route filename flags: 0
- Public gate passed: 0 (should stay 0 unless human QC has signed off)

## Candidate queue

### 1. draft_fmno_holocaster_pil_captions_smoke.mp4
- Status: `READY_FOR_HUMAN_REVIEW`
- Route safety: `OK_REVIEW_ONLY`
- Verdict: `blocked_not_synthesia_heygen_ready`
- Composite score: `65.0`
- Duration/resolution: `11.5` sec / `1080x1920`
- Audio: mean `-15.4` dB, max `-1.5` dB, passed `True`
- Visual safety: checked `True`, passed `True`, captions `pil_png_overlay`
- Candidate: `avatar_studio/outputs/holocaster_smoke_fmno_pil_captions_20260506/draft_fmno_holocaster_pil_captions_smoke.mp4`
- Contact sheet: `/Users/ellicakar/first_page_strategy/avatar_studio/v2/contact_sheets/smoke_latest_pointer_gate_cron_20260506_20260506_055657_contact_sheet.jpg`
- Scorecard: `/Users/ellicakar/first_page_strategy/avatar_studio/v2/scorecards/smoke_latest_pointer_gate_cron_20260506_20260506_055657_scorecard.json`
- Issues:
  - `missing_human_visual_signoff`
  - `missing_human_quality_score`

### 2. smoke_fmno_audio_too_quiet.mp4
- Status: `ENGINEERING_FIX_REQUIRED`
- Route safety: `OK_REVIEW_ONLY`
- Verdict: `blocked_not_synthesia_heygen_ready`
- Composite score: `65.0`
- Duration/resolution: `11.506` sec / `1080x1920`
- Audio: mean `-55.4` dB, max `-41.5` dB, passed `False`
- Visual safety: checked `False`, passed `True`, captions `None`
- Candidate: `/tmp/smoke_fmno_audio_too_quiet.mp4`
- Contact sheet: `None`
- Scorecard: `/Users/ellicakar/first_page_strategy/avatar_studio/v2/scorecards/smoke_fmno_audio_negative_cron_20260506_033028_scorecard.json`
- Issues:
  - `missing_human_visual_signoff`
  - `missing_human_quality_score`
  - `audio_quality_failed`
  - `audio_too_quiet_mean_volume:-55.4dB`
  - `no_caption_overlay_files_in_manifest`

### 3. draft_fmno_holocaster_caption_loudnorm_smoke.mp4
- Status: `ENGINEERING_FIX_REQUIRED`
- Route safety: `OK_REVIEW_ONLY`
- Verdict: `blocked_not_synthesia_heygen_ready`
- Composite score: `65.0`
- Duration/resolution: `11.5` sec / `1080x1920`
- Audio: mean `None` dB, max `None` dB, passed `None`
- Visual safety: checked `None`, passed `None`, captions `None`
- Candidate: `avatar_studio/outputs/holocaster_smoke_fmno_caption_loudnorm_20260506/draft_fmno_holocaster_caption_loudnorm_smoke.mp4`
- Contact sheet: `/Users/ellicakar/first_page_strategy/avatar_studio/v2/contact_sheets/smoke_fmno_caption_loudnorm_cron_20260506_010337_contact_sheet.jpg`
- Scorecard: `/Users/ellicakar/first_page_strategy/avatar_studio/v2/scorecards/smoke_fmno_caption_loudnorm_cron_20260506_010337_scorecard.json`
- Issues:
  - `missing_human_visual_signoff`
  - `missing_human_quality_score`

### 4. draft_fmno_holocaster_safe_wrapper_smoke.mp4
- Status: `ENGINEERING_FIX_REQUIRED`
- Route safety: `OK_REVIEW_ONLY`
- Verdict: `blocked_not_synthesia_heygen_ready`
- Composite score: `65.0`
- Duration/resolution: `7.821995` sec / `1080x1920`
- Audio: mean `None` dB, max `None` dB, passed `None`
- Visual safety: checked `None`, passed `None`, captions `None`
- Candidate: `avatar_studio/outputs/holocaster_smoke_fmno_20260505/draft_fmno_holocaster_safe_wrapper_smoke.mp4`
- Contact sheet: `/Users/ellicakar/first_page_strategy/avatar_studio/v2/contact_sheets/smoke_fmno_v2_qc_cron_20260506_000922_contact_sheet.jpg`
- Scorecard: `/Users/ellicakar/first_page_strategy/avatar_studio/v2/scorecards/smoke_fmno_v2_qc_cron_20260506_000922_scorecard.json`
- Issues:
  - `missing_human_visual_signoff`
  - `missing_human_quality_score`

### 5. example_marcus_worldsports_v2_local_preview.mp4
- Status: `ENGINEERING_FIX_REQUIRED`
- Route safety: `WARN_NONSTANDARD_REVIEW_NAME`
- Verdict: `blocked_not_synthesia_heygen_ready`
- Composite score: `45.0`
- Duration/resolution: `4.577007` sec / `1080x1920`
- Audio: mean `None` dB, max `None` dB, passed `None`
- Visual safety: checked `None`, passed `None`, captions `None`
- Candidate: `avatar_studio/v2/renders/example_marcus_worldsports_v2_20260503_085013/local_preview/example_marcus_worldsports_v2_local_preview.mp4`
- Contact sheet: `None`
- Scorecard: `/Users/ellicakar/first_page_strategy/avatar_studio/v2/scorecards/example_marcus_worldsports_v2_20260503_085022_scorecard.json`
- Issues:
  - `invalid_duration`
  - `missing_human_visual_signoff`
  - `missing_human_quality_score`
  - `nonstandard_review_prefix`

## Honest quality status
Automated technical/audio/visual-safety checks are not a Synthesia/HeyGen/Hedra quality proof. Public use remains blocked until human visual QC confirms no identity, face, mouth, lip-sync, logo, or brand-safety defects.
