
# MadisonJade Hermes SEO OS v1

Owned clean-room SEO operating system for FPS, FMNO and future MadisonJade brands.

Pattern: keyword map -> content briefs -> pages -> metadata/schema -> internal links -> video/social pack -> deploy -> verify -> monitor.

It does not copy any third-party product. If Elli supplies Julian Goldie AI Profit Board prompts, paste/export them into `incoming_prompts/` and convert only the reusable structure into our own prompts.

Quick commands:

Draft:
python3 /Users/ellicakar/first_page_strategy/seo-os/scripts/run_seo_sprint.py --brand fmno --mode draft --topics "old court records showing on Google" "someone Googled me and found something bad"

FMNO staging:
python3 /Users/ellicakar/first_page_strategy/seo-os/scripts/run_seo_sprint.py --brand fmno --mode staging --topics "old court records showing on Google" "private reputation repair Australia"

FPS staging:
python3 /Users/ellicakar/first_page_strategy/seo-os/scripts/run_seo_sprint.py --brand fps --mode staging --topics "AI search visibility system" "owned media authority engine"

Production mode writes deploy files and prepares git status. Add `--push` only when you want commit/push.
