#!/usr/bin/env python3
"""
Ingest Content Script
Import content from content_generator output into wiki.
"""

import os
import sys
import json
import hashlib
import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from wiki_system import WikiSystem, WikiDocument


def ingest_content(content: dict, wiki_root: Path = None) -> dict:
    """Ingest content from content_generator output into the wiki."""
    wiki = WikiSystem(wiki_root) if wiki_root else WikiSystem()
    
    # Extract content
    title = content.get("title", "Untitled")
    body = content.get("body", content.get("content", ""))
    topics = content.get("topics", content.get("concepts", []))
    tags = content.get("tags", [])
    
    if isinstance(topics, str):
        topics = [t.strip() for t in topics.split(",")]
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",")]
    
    # Generate summary
    summary = content.get("summary", "")
    if not summary and body:
        paragraphs = body.split("\n\n")
        for para in paragraphs:
            if len(para) > 50:
                summary = para[:300] + "..." if len(para) > 300 else para
                break
    
    doc_id = hashlib.md5((title + body[:100]).encode("utf-8")).hexdigest()[:12]
    
    doc = WikiDocument(
        id=doc_id,
        title=title,
        raw_content=body,
        concepts=topics[:10],
        summary=summary,
        key_points=content.get("key_points", []),
        tags=tags[:20],
        created_at=datetime.datetime.now().isoformat(),
    )
    
    wiki.documents[doc.id] = doc
    
    # Save to raw folder
    raw_file = wiki.raw_dir / f"{doc_id}.md"
    with open(raw_file, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n")
        f.write(f"Tags: {', '.join(tags)}\n")
        f.write(f"Concepts: {', '.join(topics)}\n\n")
        f.write(body)
    
    # Build wiki
    stats = wiki.build_wiki()
    
    print(f"[Done] Added content as article")
    
    return {
        "id": doc.id,
        "title": doc.title,
        "concepts": len(doc.concepts),
        "stats": stats,
    }


def ingest_json_file(file_path: str, wiki_root: Path = None) -> dict:
    """Ingest content from a JSON file."""
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Handle both single object and array of objects
    if isinstance(data, list):
        results = []
        for item in data:
            result = ingest_content(item, wiki_root)
            results.append(result)
        return {"imported": len(results), "results": results}
    else:
        result = ingest_content(data, wiki_root)
        return result


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Ingest content into wiki")
    parser.add_argument("file", help="JSON file with content")
    parser.add_argument("--wiki-root", "-w", help="Wiki root directory")
    args = parser.parse_args()
    
    result = ingest_json_file(args.file, Path(args.wiki_root) if args.wiki_root else None)
    print(f"[Result] {result}")


if __name__ == "__main__":
    main()
