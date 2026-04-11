#!/usr/bin/env python3
"""
LLM Wiki System - Core Engine
Processes raw documents into structured wiki with concepts, articles, and backlinks.
Uses MiniMax API for LLM processing with fallback to pattern-based summarization.
"""

import os
import re
import json
import hashlib
import datetime
from pathlib import Path
from typing import List, Dict, Set, Optional, Tuple
from dataclasses import dataclass, field, asdict
from collections import defaultdict

# Configuration
WIKI_ROOT = Path(__file__).parent
RAW_DIR = WIKI_ROOT / "raw"
WIKI_DIR = WIKI_ROOT / "wiki"
CONCEPTS_DIR = WIKI_ROOT / "concepts"
CACHE_DIR = WIKI_ROOT / "cache"
SEARCH_INDEX = WIKI_DIR / "search_index.json"

# MiniMax API Configuration
MINIMAX_API_KEY = os.environ.get("MINIMAX_API_KEY", "")
MINIMAX_API_URL = "https://api.minimax.io/v1/text/chatcompletion_pro"

# Fallback pattern-based processing
PATTERNS = {
    "summary": [
        r'(?i)(summary|overview|abstract|in brief)[:\s]+(.+?)(?:\n\n|\Z)',
        r'^(.+?)\n*=+\s*$',
    ],
    "topic": [
        r'(?i)^#+\s*(?:topic|subject|concept)[:\s]*([^\n]+)',
        r'(?i)^([a-z\s]+(?:\s+\w+){0,3})\s+is\s+(?:a|an|the)',
    ],
    "key_points": [
        r'(?i)(?:key|main|important|primary)\s+(?:points?|takeaways?|findings?)[:\s]+(.+?)(?:\n\n|\Z)',
    ],
}


@dataclass
class Concept:
    """Represents a wiki concept/topic."""
    id: str
    name: str
    category: str
    summary: str
    related_concepts: List[str] = field(default_factory=list)
    source_documents: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Article:
    """Represents a wiki article."""
    id: str
    title: str
    content: str
    concept_id: str
    source_file: str
    backlinks: List[str] = field(default_factory=list)
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class WikiDocument:
    """Processed wiki document."""
    id: str
    title: str
    raw_content: str
    concepts: List[str] = field(default_factory=list)
    summary: str = ""
    key_points: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    created_at: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


class MiniMaxClient:
    """MiniMax API client with fallback to pattern-based processing."""

    def __init__(self, api_key: str = ""):
        self.api_key = api_key or MINIMAX_API_KEY
        self.has_api_key = bool(self.api_key)

    def _call_api(self, messages: List[Dict], model: str = "MiniMax-Text-01") -> Optional[str]:
        """Call MiniMax API directly via HTTP."""
        if not self.has_api_key:
            return None

        try:
            import urllib.request

            payload = {
                "model": model,
                "messages": messages,
                "temperature": 0.3,
                "max_tokens": 2048,
            }

            req = urllib.request.Request(
                MINIMAX_API_URL,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )

            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result.get("choices", [{}])[0].get("message", {}).get("content", "")

        except Exception as e:
            print(f"[MiniMax API Error] {e}")
            return None

    def process_document(self, content: str, title: str = "") -> Dict:
        """Process document using MiniMax API or fallback patterns."""
        if self.has_api_key:
            result = self._process_with_llm(content, title)
            if result:
                return result

        return self._process_with_patterns(content, title)

    def _process_with_llm(self, content: str, title: str) -> Optional[Dict]:
        """Process document using MiniMax LLM."""
        system_prompt = """You are a wiki document processor. Analyze the document and extract:
1. A clear, concise summary (2-3 sentences)
2. Key topics/concepts covered (as a JSON array)
3. Key points or findings (as a JSON array of strings)
4. Relevant tags (as a JSON array)

Respond in JSON format:
{
  "summary": "...",
  "topics": ["topic1", "topic2"],
  "key_points": ["point1", "point2"],
  "tags": ["tag1", "tag2"]
}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Document title: {title}\n\nDocument content:\n{content[:4000]}"},
        ]

        response = self._call_api(messages)
        if not response:
            return None

        try:
            json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

        return None

    def _process_with_patterns(self, content: str, title: str) -> Dict:
        """Fallback pattern-based document processing."""
        result = {"summary": "", "topics": [], "key_points": [], "tags": []}

        for pattern in PATTERNS["summary"]:
            match = re.search(pattern, content, re.DOTALL | re.MULTILINE)
            if match:
                result["summary"] = match.group(2 if len(match.groups()) > 1 else 1).strip()
                break

        if not result["summary"]:
            paragraphs = content.split("\n\n")
            for para in paragraphs:
                para = para.strip()
                if len(para) > 50 and len(para) < 500:
                    result["summary"] = para
                    break

        for pattern in PATTERNS["topic"]:
            matches = re.findall(pattern, content, re.MULTILINE)
            if matches:
                result["topics"] = [m.strip() if isinstance(m, str) else m[0].strip() for m in matches][:10]
                break

        if not result["topics"]:
            words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}\b', content[:1000])
            seen = set()
            for w in words:
                if w.lower() not in seen:
                    seen.add(w.lower())
                    result["topics"].append(w)
                    if len(result["topics"]) >= 5:
                        break

        for pattern in PATTERNS["key_points"]:
            matches = re.findall(pattern, content, re.DOTALL)
            if matches:
                result["key_points"] = [m.strip() for m in matches[:5]]
                break

        if not result["key_points"]:
            bullets = re.findall(r'^\s*[-*•]\s+(.+?)$', content, re.MULTILINE)
            if bullets:
                result["key_points"] = [b.strip() for b in bullets[:5]]

        words = re.findall(r'\b[a-z]{4,}\b', content.lower())
        freq = defaultdict(int)
        for w in words:
            freq[w] += 1

        stopwords = {"this", "that", "with", "from", "have", "been", "will", "were", "they", "their"}
        sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
        result["tags"] = [w for w, _ in sorted_words if w not in stopwords][:10]

        return result


class WikiSystem:
    """Main wiki system engine."""

    def __init__(self, wiki_root: Path = None):
        self.wiki_root = Path(wiki_root) if wiki_root else WIKI_ROOT
        self.raw_dir = self.wiki_root / "raw"
        self.wiki_dir = self.wiki_root / "wiki"
        self.concepts_dir = self.wiki_root / "concepts"
        self.cache_dir = self.wiki_root / "cache"

        for d in [self.raw_dir, self.wiki_dir, self.concepts_dir, self.cache_dir]:
            d.mkdir(parents=True, exist_ok=True)

        self.llm_client = MiniMaxClient()
        self.documents: Dict[str, WikiDocument] = {}
        self.concepts: Dict[str, Concept] = {}
        self.articles: Dict[str, Article] = {}
        self.search_index: Dict[str, List[str]] = defaultdict(list)

        self._load_existing_data()

    def _load_existing_data(self):
        """Load existing wiki data from disk."""
        if SEARCH_INDEX.exists():
            try:
                with open(SEARCH_INDEX, "r", encoding="utf-8") as f:
                    self.search_index = defaultdict(list, json.load(f))
            except (json.JSONDecodeError, IOError):
                pass

        if self.concepts_dir.exists():
            for concept_file in self.concepts_dir.glob("*.json"):
                try:
                    with open(concept_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        concept = Concept(**data)
                        self.concepts[concept.id] = concept
                except (json.JSONDecodeError, IOError):
                    pass

        if self.wiki_dir.exists():
            for article_file in self.wiki_dir.rglob("*.md"):
                try:
                    with open(article_file, "r", encoding="utf-8") as f:
                        content = f.read()
                        match = re.match(r'^---\n(.+?)\n---\n', content, re.DOTALL)
                        if match:
                            metadata = self._parse_frontmatter(match.group(1))
                            article = Article(
                                id=metadata.get("id", article_file.stem),
                                title=metadata.get("title", article_file.stem),
                                content=content,
                                concept_id=metadata.get("concept_id", ""),
                                source_file=metadata.get("source_file", ""),
                                backlinks=metadata.get("backlinks", []),
                                created_at=metadata.get("created_at", ""),
                                updated_at=metadata.get("updated_at", ""),
                            )
                            self.articles[article.id] = article
                except IOError:
                    pass

    def _parse_frontmatter(self, fm_text: str) -> Dict:
        """Parse YAML-like frontmatter."""
        result = {}
        for line in fm_text.split("\n"):
            if ":" in line:
                key, value = line.split(":", 1)
                result[key.strip()] = value.strip().strip('"').strip("'")
        return result

    def _generate_id(self, text: str) -> str:
        """Generate a unique ID from text."""
        return hashlib.md5(text.encode("utf-8")).hexdigest()[:12]

    def _extract_title(self, content: str, filename: str = "") -> str:
        """Extract title from content or filename."""
        match = re.match(r'^#\s+(.+?)$', content, re.MULTILINE)
        if match:
            return match.group(1).strip()

        first_line = content.split("\n")[0].strip()
        if len(first_line) < 100 and not first_line.startswith(("-", "*", ">")):
            return first_line

        return Path(filename).stem.replace("_", " ").replace("-", " ").title()

    def _extract_raw_content(self, file_path: Path) -> Tuple[str, str]:
        """Extract raw content from various file types."""
        content = ""
        title = ""

        try:
            if file_path.suffix.lower() in [".md", ".txt"]:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                title = self._extract_title(content, file_path.name)

            elif file_path.suffix.lower() == ".html":
                with open(file_path, "r", encoding="utf-8") as f:
                    html = f.read()
                text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
                text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
                text = re.sub(r'<[^>]+>', ' ', text)
                text = re.sub(r'\s+', ' ', text).strip()
                content = text
                title = self._extract_title(text, file_path.name)

            elif file_path.suffix.lower() == ".pdf":
                with open(file_path, "rb") as f:
                    data = f.read()
                text = data.decode("latin-1", errors="ignore")
                text_blocks = re.findall(r'BT\s+(.+?)\s+ET', text, re.DOTALL)
                content = " ".join(text_blocks)
                title = self._extract_title(content, file_path.name)

        except Exception as e:
            print(f"[Error reading {file_path}] {e}")

        return content, title

    def process_file(self, file_path: Path) -> Optional[WikiDocument]:
        """Process a single file into a wiki document."""
        content, title = self._extract_raw_content(file_path)
        if not content:
            return None

        processed = self.llm_client.process_document(content, title)

        doc = WikiDocument(
            id=self._generate_id(content[:200]),
            title=title,
            raw_content=content,
            concepts=processed.get("topics", []),
            summary=processed.get("summary", ""),
            key_points=processed.get("key_points", []),
            tags=processed.get("tags", []),
            created_at=datetime.datetime.now().isoformat(),
        )

        return doc

    def ingest_folder(self, folder_path: Path = None) -> List[WikiDocument]:
        """Ingest all supported files from a folder."""
        folder = Path(folder_path) if folder_path else self.raw_dir
        supported_extensions = [".txt", ".md", ".html", ".pdf"]
        documents = []

        if not folder.exists():
            print(f"[Error] Folder not found: {folder}")
            return documents

        for ext in supported_extensions:
            for file_path in folder.rglob(f"*{ext}"):
                print(f"[Processing] {file_path.name}")
                doc = self.process_file(file_path)
                if doc:
                    self.documents[doc.id] = doc
                    documents.append(doc)
                    self._build_search_index(doc)

        return documents

    def _build_search_index(self, doc: WikiDocument):
        """Build search index for a document."""
        for word in re.findall(r'\b\w+\b', doc.title.lower()):
            if len(word) > 2:
                self.search_index[word].append(doc.id)

        for tag in doc.tags:
            self.search_index[tag.lower()].append(doc.id)

        for concept in doc.concepts:
            for word in re.findall(r'\b\w+\b', concept.lower()):
                if len(word) > 2:
                    self.search_index[word].append(doc.id)

    def build_wiki(self) -> Dict[str, int]:
        """Build structured wiki from processed documents."""
        stats = {"concepts": 0, "articles": 0, "errors": 0}

        concept_index = defaultdict(list)

        for doc_id, doc in self.documents.items():
            for concept_name in doc.concepts:
                concept_id = self._generate_id(concept_name.lower())
                concept_index[concept_id].append((concept_name, doc))

        for concept_id, items in concept_index.items():
            primary_name = items[0][0]
            related = [name for name, _ in items[1:] if name != primary_name]

            concept = Concept(
                id=concept_id,
                name=primary_name,
                category=self._categorize_concept(primary_name),
                summary=items[0][1].summary,
                related_concepts=related[:10],
                source_documents=[doc_id for _, doc in items],
                tags=items[0][1].tags,
                created_at=datetime.datetime.now().isoformat(),
                updated_at=datetime.datetime.now().isoformat(),
            )

            self.concepts[concept_id] = concept
            stats["concepts"] += 1

        for doc_id, doc in self.documents.items():
            article_id = self._generate_id(doc.title)
            backlinks = self._find_backlinks(doc)

            article = Article(
                id=article_id,
                title=doc.title,
                content=self._render_article_content(doc),
                concept_id=self._find_concept_id(doc),
                source_file="",
                backlinks=backlinks,
                created_at=doc.created_at,
                updated_at=datetime.datetime.now().isoformat(),
            )

            self.articles[article_id] = article
            stats["articles"] += 1

        self._save_concepts()
        self._save_articles()
        self._save_search_index()
        self._create_index_files()

        return stats

    def _categorize_concept(self, name: str) -> str:
        """Categorize a concept based on name patterns."""
        categories = {
            "technology": ["ai", "ml", "data", "tech", "software", "system", "api"],
            "business": ["market", "business", "strategy", "growth", "revenue", "sales"],
            "marketing": ["seo", "content", "brand", "social", "campaign", "ads"],
            "general": [],
        }

        name_lower = name.lower()
        for category, keywords in categories.items():
            if any(kw in name_lower for kw in keywords):
                return category

        return "general"

    def _find_backlinks(self, doc: WikiDocument) -> List[str]:
        """Find articles that link to this document."""
        backlinks = []
        for other_id, other_doc in self.documents.items():
            if other_id == doc.id:
                continue
            for concept in doc.concepts:
                if concept.lower() in other_doc.raw_content.lower():
                    backlinks.append(other_id)
        return list(set(backlinks))[:10]

    def _find_concept_id(self, doc: WikiDocument) -> str:
        """Find the primary concept ID for an article."""
        if doc.concepts:
            primary = doc.concepts[0]
            return self._generate_id(primary.lower())
        return self._generate_id(doc.title.lower())

    def _render_article_content(self, doc: WikiDocument) -> str:
        """Render article content as markdown."""
        md = f"---\n"
        md += f"id: {doc.id}\n"
        md += f"title: {doc.title}\n"
        md += f"concept_id: {self._find_concept_id(doc)}\n"
        md += f"created_at: {doc.created_at}\n"
        md += f"tags: {', '.join(doc.tags)}\n"
        md += f"---\n\n"
        md += f"# {doc.title}\n\n"

        if doc.summary:
            md += f"## Summary\n\n{doc.summary}\n\n"

        if doc.key_points:
            md += f"## Key Points\n\n"
            for point in doc.key_points:
                md += f"- {point}\n"
            md += f"\n"

        md += f"## Content\n\n{doc.raw_content}\n\n"

        if doc.concepts:
            md += f"## Related Concepts\n\n"
            for concept in doc.concepts:
                md += f"- [[{concept}]]\n"
            md += f"\n"

        return md

    def _save_concepts(self):
        """Save concepts to disk."""
        for concept_id, concept in self.concepts.items():
            concept_file = self.concepts_dir / f"{concept_id}.json"
            with open(concept_file, "w", encoding="utf-8") as f:
                json.dump(concept.to_dict(), f, indent=2)

    def _save_articles(self):
        """Save articles to disk."""
        for article_id, article in self.articles.items():
            article_dir = self.wiki_dir / article_id[:2]
            article_dir.mkdir(exist_ok=True)
            article_file = article_dir / f"{article_id}.md"
            with open(article_file, "w", encoding="utf-8") as f:
                f.write(article.content)

    def _save_search_index(self):
        """Save search index to disk."""
        with open(SEARCH_INDEX, "w", encoding="utf-8") as f:
            json.dump(dict(self.search_index), f, indent=2)

    def _create_index_files(self):
        """Create wiki index files."""
        index_md = "---\ntitle: Wiki Index\n---\n\n# Wiki Index\n\n"
        index_md += f"Total Concepts: {len(self.concepts)}\n\n"
        index_md += f"Total Articles: {len(self.articles)}\n\n"

        by_category = defaultdict(list)
        for concept in self.concepts.values():
            by_category[concept.category].append(concept)

        index_md += "## Concepts by Category\n\n"
        for category in sorted(by_category.keys()):
            index_md += f"### {category.title()}\n\n"
            for concept in sorted(by_category[category], key=lambda c: c.name):
                index_md += f"- [[{concept.name}]]\n"
            index_md += "\n"

        index_file = self.wiki_dir / "index.md"
        with open(index_file, "w", encoding="utf-8") as f:
            f.write(index_md)

        recent_md = "---\ntitle: Recent Additions\n---\n\n# Recent Additions\n\n"
        sorted_articles = sorted(self.articles.values(), key=lambda a: a.created_at, reverse=True)
        for article in sorted_articles[:20]:
            recent_md += f"- [[{article.title}]] ({article.created_at[:10]})\n"

        recent_file = self.wiki_dir / "recent.md"
        with open(recent_file, "w", encoding="utf-8") as f:
            f.write(recent_md)

    def search(self, query: str, limit: int = 10) -> List[Dict]:
        """Search the wiki."""
        results = []
        query_words = set(re.findall(r'\b\w+\b', query.lower()))

        scored = defaultdict(float)
        for word in query_words:
            if len(word) < 2:
                continue
            for doc_id in self.search_index.get(word, []):
                scored[doc_id] += 1.0

        sorted_ids = sorted(scored.items(), key=lambda x: x[1], reverse=True)
        for doc_id, score in sorted_ids[:limit]:
            if doc_id in self.documents:
                doc = self.documents[doc_id]
                results.append({
                    "id": doc.id,
                    "title": doc.title,
                    "summary": doc.summary,
                    "score": score,
                    "tags": doc.tags,
                })

        return results

    def query(self, question: str) -> Dict:
        """Answer a natural language question about the wiki."""
        results = self.search(question, limit=5)

        if not results and self.llm_client.has_api_key:
            context = self._build_context_for_query(question)
            if context:
                answer = self._query_llm(question, context)
                if answer:
                    return {"answer": answer, "sources": []}

        return {
            "answer": self._generate_fallback_answer(results, question),
            "sources": results,
        }

    def _build_context_for_query(self, question: str) -> str:
        """Build context string for LLM query."""
        relevant_docs = self.search(question, limit=3)
        if not relevant_docs:
            return ""

        context_parts = []
        for doc in relevant_docs:
            context_parts.append(f"## {doc['title']}\n{doc['summary']}")

        return "\n\n".join(context_parts)

    def _query_llm(self, question: str, context: str) -> Optional[str]:
        """Query MiniMax LLM for answer."""
        if not self.llm_client.has_api_key:
            return None

        messages = [
            {"role": "system", "content": "You are a helpful wiki assistant. Answer questions based on the provided context."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ]

        return self.llm_client._call_api(messages)

    def _generate_fallback_answer(self, results: List[Dict], question: str) -> str:
        """Generate a fallback answer without LLM."""
        if not results:
            return "I couldn't find relevant information in the wiki. Try rephrasing your question or adding more documents."

        answer = "Based on the wiki, here are relevant results:\n\n"
        for i, result in enumerate(results[:3], 1):
            answer += f"{i}. **{result['title']}**: {result['summary']}\n\n"

        return answer


def main():
    """Main entry point for wiki processing."""
    import argparse

    parser = argparse.ArgumentParser(description="LLM Wiki System")
    parser.add_argument("--folder", "-f", type=str, help="Folder to ingest")
    parser.add_argument("--rebuild", "-r", action="store_true", help="Rebuild entire wiki")
    args = parser.parse_args()

    wiki = WikiSystem()

    folder = Path(args.folder) if args.folder else wiki.raw_dir
    print(f"[Ingesting] {folder}")

    documents = wiki.ingest_folder(folder)
    print(f"[Processed] {len(documents)} documents")

    if documents or args.rebuild:
        stats = wiki.build_wiki()
        print(f"[Built Wiki] {stats['concepts']} concepts, {stats['articles']} articles")

    print("[Done]")


if __name__ == "__main__":
    main()
