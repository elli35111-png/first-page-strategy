
#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re, subprocess
from datetime import datetime
from pathlib import Path
from html import escape
ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'config' / 'brands.json').read_text())
BANNED_FMNO = ['guaranteed removal', 'guaranteed ranking', 'bury bad results', 'suppress results', 'manipulate google', 'flood google']
def slugify(text: str) -> str:
    text = text.lower().replace('™','')
    text = re.sub(r"[^a-z0-9]+", '-', text).strip('-')
    return text[:80].strip('-') or 'seo-guide'
def title_case_topic(topic: str) -> str:
    small={'a','an','the','and','or','for','to','on','in','of','with','from'}
    return ' '.join(w.capitalize() if i==0 or w.lower() not in small else w.lower() for i,w in enumerate(topic.split()))
def fmno_guide(topic: str) -> dict:
    t = topic.strip(); tc = title_case_topic(t)
    return {'eyebrow':'Private reputation repair','title':f'{tc} — Options, Limits and Private Next Steps | Fix My Name Online™','h1':f'{tc}: what to check before you panic','description':f'Private FixMyNameOnline™ guide to {t}: evidence, search-risk mapping, removal-pathway review, positive search assets and realistic next steps.','intro':f'If {t} is the problem, the first step is not panic or public confrontation. The first step is a private evidence map: what appears, where it appears, what Google is showing, whether a correction or removal pathway may exist, and what truthful positive assets are missing from the search result page.','sections':[['Start with the actual search result page','Search problems are often broader than one URL. Check the exact name, previous names, business names, locations, images, review terms and associated phrases. Screenshots, dates, snippets and URLs matter because they show what a real person may see before they trust you.'],['Separate removal pathways from reputation gaps','Some pages may have a correction, privacy, outdated-content, platform-reporting or publisher-review pathway. Other results may not be removable. A proper plan separates those paths early so you do not waste time chasing impossible outcomes.'],['Build the fuller current story','When search results are incomplete or outdated, approved positive assets can help show the current picture: profiles, business pages, service pages, interviews, FAQs, evidence-led explanations and helpful articles. These assets must be truthful and approved before publishing.'],['Use monitoring instead of guessing','Search results change. A private campaign should track what Google shows, whether new pages appear, whether snippets change, and whether owned assets are being discovered. Monitoring turns reputation repair from panic into a managed process.'],['Know the limits','Search engines, publishers and platforms make their own decisions. No responsible service can guarantee removal, de-indexing, review removal or rankings. The useful work is evidence, realistic pathway review, stronger truthful assets and ongoing search protection.']],'faqs':[['Can this result be removed from Google?','Sometimes there may be a pathway, but it depends on the source, accuracy, privacy facts, age, public interest, platform policy and evidence. A review is needed before making any claim.'],['What if removal is not realistic?','Then the strategy usually shifts to building accurate, current, approved assets so searchers can see more than the damaging or outdated result.'],['Is this confidential?','FixMyNameOnline™ is designed as a private first step. Public assets are only created from approved, truthful information.']]}
def fps_page(topic: str, brand: dict) -> dict:
    t=topic.strip(); tc=title_case_topic(t); slug=slugify(t)
    return {'slug':slug,'title':f'{tc} | First Page Strategy™','description':f'First Page Strategy™ guide to {t}: authority engines, AI search visibility, owned media and practical SEO content operations.','h1':f'{tc}: build the authority engine before you chase attention','sections':[['The new search surface is bigger than Google blue links','AI answers, YouTube, social feeds, knowledge panels, snippets and brand mentions all shape whether a buyer trusts you. The work is not one blog post. It is an owned authority system.'],['Turn topics into operating lanes','A real content operation separates strategy, keyword mapping, drafting, internal links, video, distribution and monitoring. That keeps publishing consistent without losing quality control.'],['Pair every important page with media','A written page can rank. A video can travel. A short clip can create demand. The strongest campaigns pair pages, videos, snippets and social proof around the same commercial topic.'],['Measure discovery and trust','Search Console, analytics, indexing checks, social engagement and conversion events show what the market is responding to. The system improves by reading those signals every week.']],'faqs':[['Is this just SEO content?','No. It is a publishing and authority system that connects search, social, video and conversion pages.'],['Can AI help?','Yes, but only inside a controlled workflow with brand context, human QC, deployment checks and monitoring.'],['What should a business build first?','Start with the service/pillar pages that explain what you sell, then build support guides and videos around the questions buyers already ask.']]}
def html_page(page: dict, brand: dict) -> str:
    sections=''.join(f'<h2>{escape(h)}</h2><p>{escape(p)}</p>' for h,p in page['sections']); faqs=''.join(f'<h3>{escape(q)}</h3><p>{escape(a)}</p>' for q,a in page['faqs'])
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(page['title'])}</title><meta name="description" content="{escape(page['description'])}"><style>body{{font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;background:#07111f;color:#f5f7fb;line-height:1.6;margin:0}}main{{max-width:860px;margin:auto;padding:42px 20px}}a{{color:#63d5ff}}.card{{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:22px;padding:28px}}.cta{{display:inline-block;background:#08a6c9;color:#00111a;border-radius:12px;padding:13px 18px;font-weight:800;text-decoration:none}}</style></head><body><main><article class="card"><p>{escape(brand['name'])}</p><h1>{escape(page['h1'])}</h1><p>{escape(page['description'])}</p>{sections}<h2>FAQs</h2>{faqs}<p><a class="cta" href="{escape(brand['cta_url'])}">{escape(brand['cta'])}</a></p></article></main></body></html>'''
def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
def run(cmd, cwd):
    print('$', ' '.join(cmd), f'(cwd={cwd})'); return subprocess.run(cmd, cwd=str(cwd), text=True, capture_output=True)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--brand', choices=CONFIG.keys(), required=True); ap.add_argument('--mode', choices=['draft','staging','production'], default='draft'); ap.add_argument('--topics', nargs='+', required=True); ap.add_argument('--push', action='store_true'); args=ap.parse_args()
    brand=CONFIG[args.brand]; stamp=datetime.utcnow().strftime('%Y%m%dT%H%M%SZ'); run_dir=ROOT/'runs'/f'{stamp}_{args.brand}_{args.mode}'; run_dir.mkdir(parents=True, exist_ok=True)
    if args.brand=='fmno':
        guides={slugify(t): fmno_guide(t) for t in args.topics}; text=json.dumps(guides, ensure_ascii=False).lower(); hits=[b for b in BANNED_FMNO if b in text]
        if hits: raise SystemExit('FMNO claim-risk failure: '+', '.join(hits))
        write_json(run_dir/'generated_seo_guides.json', guides); (run_dir/'DEPLOY_NOTES.md').write_text(f"# FMNO SEO Sprint {stamp}\n\nGenerated {len(guides)} guide records.\n")
        if args.mode in ['staging','production']:
            repo=Path(brand['repo']); write_json(repo/brand['json_path'], guides); print(f'Wrote FMNO deploy JSON: {repo/brand["json_path"]}')
            py=run(['python3','-m','py_compile','server.py'], repo); print(py.stdout or py.stderr)
            if py.returncode: raise SystemExit(py.returncode)
            status=run(['git','status','--short'], repo); print(status.stdout)
            if args.push:
                run(['git','add','server.py'], repo); run(['git','add','-f','generated_seo_guides.json'], repo); run(['git','commit','-m',f'seo-os: add generated FMNO guides {stamp}'], repo); push=run(['git','push'], repo); print(push.stdout or push.stderr)
    else:
        pages=[fps_page(t, brand) for t in args.topics]; write_json(run_dir/'pages.json', pages)
        for p in pages:
            out=run_dir/'html'/p['slug']/'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(html_page(p, brand))
        (run_dir/'DEPLOY_NOTES.md').write_text(f"# FPS SEO Sprint {stamp}\n\nGenerated {len(pages)} static pages.\n")
        if args.mode in ['staging','production']:
            repo=Path(brand['repo']); content_dir=repo/brand['content_dir']; content_dir.mkdir(exist_ok=True); cards=[]
            for p in pages:
                out=content_dir/p['slug']/'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(html_page(p, brand)); cards.append(f'<li><a href="/insights/{p["slug"]}/">{escape(p["h1"])}</a><br>{escape(p["description"])}</li>')
            (content_dir/'index.html').write_text('<!doctype html><html><head><meta charset="utf-8"><title>Insights | First Page Strategy™</title></head><body><h1>First Page Strategy™ Insights</h1><ul>'+''.join(cards)+'</ul></body></html>')
            print(f'Wrote FPS static pages under {content_dir}'); status=run(['git','status','--short'], repo); print(status.stdout)
            if args.push:
                run(['git','add','insights'], repo); run(['git','commit','-m',f'seo-os: add FPS authority pages {stamp}'], repo); push=run(['git','push'], repo); print(push.stdout or push.stderr)
    print(f'Run pack: {run_dir}')
if __name__ == '__main__': main()
