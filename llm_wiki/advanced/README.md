# LLM Wiki Advanced Modules

Advanced wiki functionality for First Page Strategy including AI-powered categorization, bidirectional linking, hierarchical browsing, and pipeline integration.

## Modules

### 1. auto_categorize.py
AI-powered topic/concept assignment for wiki entries.

**Features:**
- Automatic category suggestion based on content analysis
- Keyword extraction and scoring
- Concept/entity extraction (emails, URLs, company names)
- Batch scanning and categorization of all wiki entries
- Custom category creation

**Usage:**
```bash
# Scan and categorize all wiki entries
python auto_categorize.py --scan

# Categorize a specific file
python auto_categorize.py --file path/to/file.md

# Categorize text directly
python auto_categorize.py --text "Your content here"
```

### 2. backlink_generator.py
Creates bidirectional links between related wiki pages.

**Features:**
- Automatic discovery of related entries via content similarity
- Wiki-style `[[link]]` syntax support
- Backlink index generation
- Orphan page detection (pages with no incoming links)
- Link validation and broken link marking

**Usage:**
```bash
# Generate complete backlink index
python backlink_generator.py --generate

# Get backlink report
python backlink_generator.py --report

# Show backlinks for specific entry
python backlink_generator.py --backlinks "Entry Title"

# Add link between entries
python backlink_generator.py --add-link "Source" "Target"
```

### 3. concept_tree.py
Hierarchical concept browser organizing wiki entries into a tree structure.

**Features:**
- Multiple hierarchy types (Client Journey, Content Operations, etc.)
- Automatic hierarchy inference from entry categories
- Breadcrumb navigation
- Sibling and child entry discovery
- HTML export for web display
- ASCII tree rendering for CLI

**Usage:**
```bash
# Build concept tree from wiki entries
python concept_tree.py --build

# Display tree in text format
python concept_tree.py --display --depth 3

# Get breadcrumbs for an entry
python concept_tree.py --breadcrumbs "Entry Title"

# Export as HTML
python concept_tree.py --export-html output.html
```

### 4. weekly_digest.py
Auto-generates weekly summaries of new wiki entries.

**Features:**
- Weekly digest generation with statistics
- Category breakdown of new content
- Word count and link metrics
- HTML email format output
- Week-over-week comparison
- Digest history and archival

**Usage:**
```bash
# Generate digest for current week
python weekly_digest.py --generate

# List recent digests
python weekly_digest.py --list

# Compare weeks
python weekly_digest.py --compare

# Output as email HTML
python weekly_digest.py --email-html
```

### 5. integration.py
Connects wiki to pipeline_system.py for auto-ingestion.

**Features:**
- Automatic wiki entry creation from new clients
- Lead-to-wiki entry conversion
- Content calendar item to wiki conversion
- Bidirectional sync tracking
- Database relationship management

**Usage:**
```bash
# Initialize database table
python integration.py --init-db

# Full sync of all pipeline data
python integration.py --sync-all

# Sync only new clients
python integration.py --sync-clients

# Sync leads filtered by stage
python integration.py --sync-leads --stage qualified
```

### 6. timeline.py
Visual timeline of wiki growth and content evolution.

**Features:**
- Entry creation and modification tracking
- Growth metrics (entries, words, links over time)
- Milestone detection (every 10 entries, word count thresholds)
- ASCII text visualization
- Interactive HTML with Chart.js
- JSON export for integration
- Growth streak calculation

**Usage:**
```bash
# Scan and build timeline
python timeline.py --scan

# Display text timeline
python timeline.py --display --months 3

# Export as HTML
python timeline.py --export-html timeline.html

# Show current growth streak
python timeline.py --streak
```

## Quick Start

```bash
cd ~/first_page_strategy/llm_wiki/advanced

# First, scan your wiki to build all indexes
python auto_categorize.py --scan
python backlink_generator.py --generate
python concept_tree.py --build
python timeline.py --scan

# Generate initial digest
python weekly_digest.py --generate

# If using pipeline integration
python integration.py --init-db
python integration.py --sync-all
```

## Configuration

All modules use these default paths:
- Wiki Directory: `~/first_page_strategy/llm_wiki/wiki`
- Concepts: `~/first_page_strategy/llm_wiki/concepts`
- Cache: `~/first_page_strategy/llm_wiki/cache`

Override by passing parameters to class constructors.

## Module Integration

All modules are designed to work together:

1. **AutoCategorizer** categorizes entries → feeds **ConceptTree**
2. **BacklinkGenerator** creates links → feeds **WeeklyDigest** (link counts)
3. **Integration** creates entries → feeds all other modules
4. **Timeline** tracks all changes → feeds **WeeklyDigest** (growth stats)

Use `advanced/__init__.py` to import all modules:
```python
from advanced import (
    AutoCategorizer, BacklinkGenerator, ConceptTree,
    WeeklyDigest, WikiPipelineIntegrator, WikiTimeline
)
```
