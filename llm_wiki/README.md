# LLM Wiki System

A personal knowledge base system inspired by Andrej Karpathy's approach for First Page Strategy content agency. Uses MiniMax API for LLM processing with fallback to pattern-based summarization.

## Features

- **Document Processing**: Ingest raw documents (txt, md, html, pdf) and process into structured wiki
- **Concept Extraction**: Automatically identify key topics and concepts
- **Backlinks**: Automatic linking between related articles
- **Search**: Fast keyword search across all content
- **Natural Language Query**: Ask questions about your knowledge base
- **Web Interface**: Flask-based web UI for browsing and querying

## Folder Structure

```
llm_wiki/
├── wiki_system.py      # Core processing engine
├── wiki_app.py        # Flask web interface
├── ingest_folder.py   # Bulk import from folder
├── ingest_url.py      # Scrape and ingest URLs
├── ingest_content.py  # Import from content_generator
├── raw/               # Raw documents input
├── wiki/              # Structured wiki articles
├── concepts/          # Concept definitions (JSON)
├── cache/             # Cached processing
└── templates/        # Flask templates
```

## Installation

```bash
pip install flask
```

## Configuration

Set your MiniMax API key (optional - falls back to pattern-based processing if not set):

```bash
export MINIMAX_API_KEY="your-api-key"
```

## Usage

### Processing Raw Documents

Drop txt, md, html, or pdf files into the `raw/` folder and run:

```bash
python wiki_system.py
```

Or specify a different folder:

```bash
python wiki_system.py --folder /path/to/documents
```

### Web Interface

Start the Flask server:

```bash
python wiki_app.py
```

Access at http://localhost:5000

### Ingest Scripts

**Ingest from folder:**
```bash
python ingest_folder.py /path/to/documents
```

**Ingest from URL:**
```bash
python ingest_url.py https://example.com/article
```

**Ingest from content_generator JSON:**
```bash
python ingest_content.py content.json
```

## API Endpoints

- `GET /` - Home page
- `POST /api/query` - Query with natural language ({"question": "..."})
- `GET /api/search?q=keyword` - Search by keyword
- `GET /api/concepts` - List all concepts by category
- `GET /api/concept/<id>` - Get specific concept
- `GET /api/articles` - List recent articles
- `GET /api/article/<id>` - Get specific article
- `GET /api/tags` - List all tags
- `GET /api/tag/<tag>` - Get documents by tag
- `POST /api/rebuild` - Rebuild wiki from raw folder

## Architecture

1. **Raw Input**: Documents dropped in `raw/` folder
2. **Processing**: `wiki_system.py` processes documents using MiniMax API or fallback patterns
3. **Structured Wiki**: Output goes to `wiki/` (articles) and `concepts/` (concept JSON files)
4. **Search Index**: `search_index.json` enables fast lookups
5. **Web Interface**: Flask app serves the wiki at `/`

## MiniMax API

The system uses MiniMax API for:
- Document summarization
- Topic/concept extraction
- Natural language Q&A

If no API key is set, falls back to pattern-based extraction:
- Regex patterns for summaries, topics, key points
- Frequency analysis for tags
- Title extraction from headings/first lines
