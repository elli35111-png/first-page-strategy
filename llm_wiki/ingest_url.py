#!/usr/bin/env python3
"""
Ingest URL Script
Scrape content from URLs and add to wiki.
"""

import os
import sys
import re
import json
import hashlib
import datetime
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

# Add parent to path for import
sys.path.insert(0, str(Path(__file__).parent))

from wiki_system import WikiSystem, WikiDocument


def fetch_url(url: str) -> dict:
    """Fetch content from a URL."""
    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(req, timeout=30) as response:
            html = response.read().decode("utf-8", errors="ignore")
            
            # Extract title
            title_match = re.search(r'<title[^>]*>([^<]+)</title>', html, re.IGNORECASE)
            title = title_match.group(1).strip() if title_match else url
            
            # Remove scripts, styles, and tags
            text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<[^>]+>', ' ', text)
            text = re.sub(r'\s+', ' ', text).strip()
            
            return {
                "url": url,
                "title": title,
                "content": text[:10000],  # Limit content
                "success": True,
            }
            
    except (URLError, HTTPError) as e:
        return {"url": url, "success": False, "error": str(e)}


def ingest_url(url: str, wiki_root: Path = None) -> dict:
    """Ingest a URL into the wiki."""
    wiki = WikiSystem(wiki_root) if wiki_root else WikiSystem()
    
    print(f"[Fetching] {url}")
    data = fetch_url(url)
    
    if not data["success"]:
        print(f"[Error] Failed to fetch URL: {data.get('error')}")
        return {"error": data.get("error")}
    
    print(f"[Processing] {data['title']}")
    
    # Process document
    processed = wiki.llm_client.process_document(data["content"], data["title"])
    
    doc_id = hashlib.md5(data["content"][:200].encode("utf-8")).hexdigest()[:12]
    
    doc = WikiDocument(
        id=doc_id,
        title=data["title"],
        raw_content=data["content"],
        concepts=processed.get("topics", []),
        summary=processed.get("summary", ""),
        key_points=processed.get("key_points", []),
        tags=processed.get("tags", []),
        created_at=datetime.datetime.now().isoformat(),
    )
    
    wiki.documents[doc.id] = doc
    
    # Save raw content to raw folder
    raw_file = wiki.raw_dir / f"{doc_id}.txt"
    with open(raw_file, "w", encoding="utf-8") as f:
        f.write(f"# Source: {url}\n\n")
        f.write(f"# Title: {data['title']}\n\n")
        f.write(doc.raw_content)
    
    # Build wiki
    stats = wiki.build_wiki()
    
    print(f"[Done] Added URL as {stats['articles']} article(s)")
    
    return {
        "id": doc.id,
        "title": doc.title,
        "concepts": len(doc.concepts),
        "stats": stats,
    }


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Ingest URL into wiki")
    parser.add_argument("url", help="URL to ingest")
    parser.add_argument("--wiki-root", "-w", help="Wiki root directory")
    args = parser.parse_args()
    
    result = ingest_url(args.url, Path(args.wiki_root) if args.wiki_root else None)
    print(f"[Result] {result}")


if __name__ == "__main__":
    main()
