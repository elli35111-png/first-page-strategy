#!/usr/bin/env python3
"""
Ingest Folder Script
Bulk import documents from a folder into the wiki.
"""

import os
import sys
from pathlib import Path

# Add parent to path for import
sys.path.insert(0, str(Path(__file__).parent))

from wiki_system import WikiSystem


def ingest_folder(folder_path: str = None, wiki_root: str = None):
    """Ingest all files from a folder into the wiki."""
    wiki = WikiSystem(WikiSystem() if not wiki_root else Path(wiki_root))
    
    if folder_path:
        folder = Path(folder_path)
    else:
        folder = wiki.raw_dir
    
    print(f"[Ingesting] Files from: {folder}")
    
    if not folder.exists():
        print(f"[Error] Folder not found: {folder}")
        return {"error": "Folder not found"}
    
    documents = wiki.ingest_folder(folder)
    print(f"[Processed] {len(documents)} documents")
    
    if documents:
        stats = wiki.build_wiki()
        print(f"[Built Wiki] {stats['concepts']} concepts, {stats['articles']} articles")
        return {
            "documents_processed": len(documents),
            "concepts": stats["concepts"],
            "articles": stats["articles"],
        }
    
    return {"documents_processed": 0}


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Ingest folder into wiki")
    parser.add_argument("folder", nargs="?", help="Folder to ingest")
    parser.add_argument("--wiki-root", "-w", help="Wiki root directory")
    args = parser.parse_args()
    
    result = ingest_folder(args.folder, args.wiki_root)
    print(f"[Result] {result}")


if __name__ == "__main__":
    main()
