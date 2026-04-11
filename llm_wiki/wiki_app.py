#!/usr/bin/env python3
"""
LLM Wiki - Flask Web Interface
Provides web UI for querying and browsing the wiki.
"""

import os
import json
from pathlib import Path
from flask import Flask, render_template, request, jsonify, abort
from wiki_system import WikiSystem

app = Flask(__name__)

# Configuration
WIKI_ROOT = Path(__file__).parent
wiki = WikiSystem(WIKI_ROOT)


@app.route("/")
def index():
    """Main wiki page."""
    return render_template("index.html", 
                         concepts_count=len(wiki.concepts),
                         articles_count=len(wiki.articles))


@app.route("/api/query", methods=["POST"])
def api_query():
    """Query the wiki with natural language."""
    data = request.get_json()
    question = data.get("question", "").strip()
    
    if not question:
        return jsonify({"error": "Question is required"}), 400
    
    result = wiki.query(question)
    return jsonify(result)


@app.route("/api/search")
def api_search():
    """Search the wiki."""
    query = request.args.get("q", "").strip()
    limit = int(request.args.get("limit", 10))
    
    if not query:
        return jsonify({"error": "Query is required"}), 400
    
    results = wiki.search(query, limit=limit)
    return jsonify({"results": results})


@app.route("/api/concepts")
def api_concepts():
    """List all concepts."""
    by_category = {}
    for concept in wiki.concepts.values():
        category = concept.category
        if category not in by_category:
            by_category[category] = []
        by_category[category].append({
            "id": concept.id,
            "name": concept.name,
            "summary": concept.summary[:200],
        })
    
    return jsonify({"categories": by_category})


@app.route("/api/concept/<concept_id>")
def api_concept(concept_id):
    """Get a specific concept."""
    if concept_id not in wiki.concepts:
        return jsonify({"error": "Concept not found"}), 404
    
    concept = wiki.concepts[concept_id]
    return jsonify(concept.to_dict())


@app.route("/api/articles")
def api_articles():
    """List recent articles."""
    limit = int(request.args.get("limit", 20))
    sorted_articles = sorted(wiki.articles.values(), key=lambda a: a.created_at, reverse=True)
    
    articles = []
    for article in sorted_articles[:limit]:
        articles.append({
            "id": article.id,
            "title": article.title,
            "concept_id": article.concept_id,
            "created_at": article.created_at,
        })
    
    return jsonify({"articles": articles})


@app.route("/api/article/<article_id>")
def api_article(article_id):
    """Get a specific article."""
    if article_id not in wiki.articles:
        return jsonify({"error": "Article not found"}), 404
    
    article = wiki.articles[article_id]
    return jsonify({
        "id": article.id,
        "title": article.title,
        "content": article.content,
        "concept_id": article.concept_id,
        "backlinks": article.backlinks,
        "created_at": article.created_at,
    })


@app.route("/api/tags")
def api_tags():
    """List all tags."""
    all_tags = set()
    for doc in wiki.documents.values():
        for tag in doc.tags:
            all_tags.add(tag)
    
    return jsonify({"tags": sorted(all_tags)})


@app.route("/api/tag/<tag>")
def api_tag(tag):
    """Get documents by tag."""
    results = wiki.search(tag, limit=20)
    return jsonify({"tag": tag, "results": results})


@app.route("/api/rebuild", methods=["POST"])
def api_rebuild():
    """Rebuild the wiki."""
    documents = wiki.ingest_folder()
    stats = wiki.build_wiki()
    return jsonify({
        "documents_processed": len(documents),
        "concepts": stats["concepts"],
        "articles": stats["articles"],
    })


def create_templates():
    """Create Flask templates directory and files."""
    templates_dir = WIKI_ROOT / "templates"
    templates_dir.mkdir(exist_ok=True)
    
    # Create base template
    base_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}LLM Wiki{% endblock %}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f5f5; color: #333; line-height: 1.6; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        header { background: #2c3e50; color: white; padding: 20px 0; margin-bottom: 30px; }
        header h1 { text-align: center; }
        nav { display: flex; justify-content: center; gap: 20px; margin-top: 10px; }
        nav a { color: white; text-decoration: none; padding: 5px 15px; border-radius: 4px; }
        nav a:hover { background: #34495e; }
        .card { background: white; border-radius: 8px; padding: 20px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; }
        input, textarea, button { width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 4px; font-size: 16px; }
        button { background: #3498db; color: white; border: none; cursor: pointer; }
        button:hover { background: #2980b9; }
        .results { margin-top: 20px; }
        .result-item { padding: 15px; border-bottom: 1px solid #eee; }
        .result-item:last-child { border-bottom: none; }
        .concept-tag { display: inline-block; background: #ecf0f1; padding: 3px 10px; border-radius: 12px; font-size: 12px; margin: 2px; }
        .nav-links { display: flex; gap: 15px; }
        .nav-links a { background: #3498db; padding: 8px 16px; border-radius: 4px; }
    </style>
</head>
<body>
    <header>
        <div class="container">
            <h1>🤖 LLM Wiki</h1>
            <nav>
                <div class="nav-links">
                    <a href="/">Home</a>
                    <a href="/concepts">Concepts</a>
                    <a href="/browse">Browse</a>
                </div>
            </nav>
        </div>
    </header>
    <main class="container">
        {% block content %}{% endblock %}
    </main>
    <footer style="text-align:center; padding: 20px; color: #999; font-size: 14px;">
        LLM Wiki System - Powered by MiniMax AI
    </footer>
</body>
</html>'''
    
    with open(templates_dir / "base.html", "w") as f:
        f.write(base_html)
    
    # Create index template
    index_html = '''{% extends "base.html" %}
{% block title %}LLM Wiki - Home{% endblock %}
{% block content %}
<div class="card">
    <h2>🔍 Ask the Wiki</h2>
    <form id="query-form">
        <div style="display: flex; gap: 10px;">
            <input type="text" id="question" placeholder="Ask a question about your knowledge base..." />
            <button type="submit">Ask</button>
        </div>
    </form>
    <div id="query-results" class="results"></div>
</div>

<div class="card">
    <h2>📚 Stats</h2>
    <div class="grid">
        <div style="text-align: center; padding: 20px;">
            <div style="font-size: 48px; color: #3498db;">{{ concepts_count }}</div>
            <div>Concepts</div>
        </div>
        <div style="text-align: center; padding: 20px;">
            <div style="font-size: 48px; color: #2ecc71;">{{ articles_count }}</div>
            <div>Articles</div>
        </div>
    </div>
</div>

<div class="card">
    <h2>🔎 Search</h2>
    <div style="display: flex; gap: 10px;">
        <input type="text" id="search-input" placeholder="Search keywords..." />
        <button onclick="doSearch()">Search</button>
    </div>
    <div id="search-results" class="results"></div>
</div>
{% endblock %}

{% block scripts %}
<script>
async function submitQuery(e) {
    e.preventDefault();
    const question = document.getElementById('question').value;
    const res = await fetch('/api/query', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({question})
    });
    const data = await res.json();
    document.getElementById('query-results').innerHTML = '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
}

async function doSearch() {
    const q = document.getElementById('search-input').value;
    const res = await fetch('/api/search?q=' + encodeURIComponent(q));
    const data = await res.json();
    let html = '';
    for (const r of data.results || []) {
        html += '<div class="result-item"><h3>' + r.title + '</h3><p>' + r.summary + '</p></div>';
    }
    document.getElementById('search-results').innerHTML = html || 'No results found';
}

document.getElementById('query-form').addEventListener('submit', submitQuery);
</script>
{% endblock %}'''
    
    with open(templates_dir / "index.html", "w") as f:
        f.write(index_html)
    
    # Create concepts template
    concepts_html = '''{% extends "base.html" %}
{% block title %}LLM Wiki - Concepts{% endblock %}
{% block content %}
<div class="card">
    <h2>📚 Concepts by Category</h2>
    <div id="concepts-list">Loading...</div>
</div>
{% endblock %}

{% block scripts %}
<script>
async function loadConcepts() {
    const res = await fetch('/api/concepts');
    const data = await res.json();
    let html = '';
    for (const [category, concepts] of Object.entries(data.categories)) {
        html += '<h3 style="margin: 20px 0 10px;">' + category.toUpperCase() + '</h3>';
        html += '<div class="grid">';
        for (const c of concepts) {
            html += '<div class="card"><h4>' + c.name + '</h4><p>' + c.summary + '...</p></div>';
        }
        html += '</div>';
    }
    document.getElementById('concepts-list').innerHTML = html;
}
loadConcepts();
</script>
{% endblock %}'''
    
    with open(templates_dir / "concepts.html", "w") as f:
        f.write(concepts_html)
    
    # Create browse template
    browse_html = '''{% extends "base.html" %}
{% block title %}LLM Wiki - Browse{% endblock %}
{% block content %}
<div class="card">
    <h2>📖 Recent Articles</h2>
    <div id="articles-list">Loading...</div>
</div>

<div class="card">
    🏷️ Tags
    <div id="tags-list">Loading...</div>
</div>
{% endblock %}

{% block scripts %}
<script>
async function loadArticles() {
    const res = await fetch('/api/articles?limit=20');
    const data = await res.json();
    let html = '';
    for (const a of data.articles) {
        html += '<div class="result-item"><a href="/article/' + a.id + '">' + a.title + '</a> <small>' + a.created_at + '</small></div>';
    }
    document.getElementById('articles-list').innerHTML = html;
}

async function loadTags() {
    const res = await fetch('/api/tags');
    const data = await res.json();
    let html = '';
    for (const t of data.tags) {
        html += '<span class="concept-tag" onclick="searchTag(\\'' + t + '\\')">' + t + '</span>';
    }
    document.getElementById('tags-list').innerHTML = html;
}

function searchTag(tag) {
    window.location.href = '/tag/' + encodeURIComponent(tag);
}

loadArticles();
loadTags();
</script>
{% endblock %}'''
    
    with open(templates_dir / "browse.html", "w") as f:
        f.write(browse_html)


if __name__ == "__main__":
    # Create templates if they don't exist
    if not (WIKI_ROOT / "templates").exists():
        create_templates()
        print("[Created templates]")
    
    # Run Flask app
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
