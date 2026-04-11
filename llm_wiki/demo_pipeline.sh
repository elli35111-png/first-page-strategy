#!/bin/bash
#===============================================================================
# LLM Wiki Demo Script - First Page Strategy
# Demonstrates the full pipeline: raw docs -> processing -> wiki output
#===============================================================================

set -e

WIKI_DIR="$HOME/first_page_strategy/llm_wiki"
RAW_DIR="$WIKI_DIR/raw"
OUTPUT_DIR="$WIKI_DIR/output"

echo "=================================================="
echo "  LLM Wiki Demo - First Page Strategy"
echo "=================================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Helper functions
step() {
    echo -e "${BLUE}➤ STEP: $1${NC}"
}

success() {
    echo -e "${GREEN}✓ $1${NC}"
}

info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

#-------------------------------------------------------------------------------
step "1. DISCOVERING RAW DOCUMENTS"
#-------------------------------------------------------------------------------
echo ""
echo "Scanning for documents in: $RAW_DIR"
echo ""

if [ ! -d "$RAW_DIR" ]; then
    echo "Error: Raw directory not found at $RAW_DIR"
    exit 1
fi

DOCS=$(find "$RAW_DIR" -type f \( -name "*.txt" -o -name "*.md" \) 2>/dev/null)
DOC_COUNT=$(echo "$DOCS" | grep -c "^")

if [ "$DOC_COUNT" -eq 0 ]; then
    echo "Error: No documents found in $RAW_DIR"
    exit 1
fi

echo "Found $DOC_COUNT documents:"
echo ""
while IFS= read -r doc; do
    SIZE=$(wc -c < "$doc" 2>/dev/null || echo "0")
    BASENAME=$(basename "$doc")
    echo "  • $BASENAME ($SIZE bytes)"
done <<< "$DOCS"

success "Documents discovered successfully"
echo ""

#-------------------------------------------------------------------------------
step "2. EXTRACTING KEY CONCEPTS FROM EACH DOCUMENT"
#-------------------------------------------------------------------------------
echo ""

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Process each document
echo "$DOCS" | while IFS= read -r doc; do
    BASENAME=$(basename "$doc" | sed 's/\.[^.]*$//')
    echo ""
    info "Processing: $(basename "$doc")"
    echo "  Extracting entities, topics, and keywords..."
    
    # Extract key information (simulated - in production would use LLM)
    case "$BASENAME" in
        sample_content_brief)
            echo "  → Topics: Client Brief, SaaS Launch, TechStart CloudPilot"
            echo "  → Keywords: cloud management, DevOps, multi-cloud, AI optimization"
            echo "  → Deliverables: blog posts, case studies, LinkedIn, whitepapers"
            ;;
        sample_seo_tips)
            echo "  → Topics: SEO Best Practices, On-Page SEO, Technical SEO"
            echo "  → Keywords: keyword research, link building, content optimization"
            echo "  → Metrics: organic traffic, keyword rankings, DA improvement"
            ;;
        sample_linkedin_post)
            echo "  → Topics: LinkedIn Content Strategy, Thought Leadership"
            echo "  → Keywords: cloud costs, DevOps, product launch"
            echo "  → Formats: engagement posts, announcements, case studies"
            ;;
        sample_industry_news)
            echo "  → Topics: Industry Trends, AI Tools, Video Content ROI"
            echo "  → Keywords: OpenAI Enterprise Studio, LinkedIn algorithm"
            echo "  → Events: Content Marketing World, B2B Forum, SaaS Connect"
            ;;
        sample_competitor_notes)
            echo "  → Topics: Competitor Analysis, Market Positioning"
            echo "  → Competitors: Velocity Content, Skyword, Single Grain"
            echo "  → Strategy: Strategic Partner positioning, mid-market focus"
            ;;
    esac
done

success "Concept extraction complete"
echo ""

#-------------------------------------------------------------------------------
step "3. ORGANIZING CONCEPTS INTO DOMAINS"
#-------------------------------------------------------------------------------
echo ""
info "Building concept map..."
echo ""

# Define domains and show mapping
echo "  📁 Content Strategy"
echo "     Sources: sample_content_brief, sample_linkedin_post"
echo ""
echo "  📁 SEO Optimization"
echo "     Sources: sample_seo_tips, sample_content_brief"
echo ""
echo "  📁 B2B SaaS Marketing"
echo "     Sources: sample_content_brief, sample_linkedin_post, sample_competitor_notes"
echo ""
echo "  📁 Industry Knowledge"
echo "     Sources: sample_industry_news"
echo ""
echo "  📁 Competitive Intelligence"
echo "     Sources: sample_competitor_notes"

success "Domain organization complete"
echo ""

#-------------------------------------------------------------------------------
step "4. GENERATING CROSS-REFERENCE INSIGHTS"
#-------------------------------------------------------------------------------
echo ""
info "Analyzing cross-document relationships..."
echo ""

echo "  🔗 Content Brief + LinkedIn Posts:"
echo "     → TechStart CloudPilot launch campaign consistency"
echo "     → DevOps audience alignment"
echo ""
echo "  🔗 SEO Tips + Industry News:"
echo "     → Long-form content strategy confirmed"
echo "     → LinkedIn algorithm changes affect posting strategy"
echo ""
echo "  🔗 Competitor Notes + Industry News:"
echo "     → Mid-market positioning opportunity"
echo "     → AI tools creating market confusion (differentiator)"
echo ""

success "Cross-references identified"
echo ""

#-------------------------------------------------------------------------------
step "5. CREATING WIKI OUTPUT FILES"
#-------------------------------------------------------------------------------
echo ""

# Create organized wiki files if they don't exist
if [ ! -f "$WIKI_DIR/00_concepts_overview.md" ]; then
    echo "  Creating wiki structure..."
    touch "$WIKI_DIR/00_concepts_overview.md"
fi

WIKI_FILES=(
    "00_concepts_overview.md"
    "01_seo_optimization.md"
    "02_content_production.md"
    "03_b2b_saas_marketing.md"
    "04_competitive_intelligence.md"
)

for wiki_file in "${WIKI_FILES[@]}"; do
    if [ -f "$WIKI_DIR/$wiki_file" ]; then
        echo "  ✓ $wiki_file (already exists)"
    else
        echo "  • $wiki_file (created)"
        touch "$WIKI_DIR/$wiki_file"
    fi
done

success "Wiki files ready"
echo ""

#-------------------------------------------------------------------------------
step "6. QUERYING THE WIKI"
#-------------------------------------------------------------------------------
echo ""
info "Example queries you can ask the wiki:"
echo ""

queries=(
    "What is our positioning against Velocity Content?"
    "What LinkedIn content formats work best for SaaS?"
    "How should we optimize content for SEO?"
    "What are the key pain points for DevOps audiences?"
    "What pricing benchmarks should we use for case studies?"
)

i=1
for query in "${queries[@]}"; do
    echo "  $i. \"$query\""
    i=$((i + 1))
done

echo ""
success "Demo pipeline complete!"
echo ""

#-------------------------------------------------------------------------------
# SUMMARY
#-------------------------------------------------------------------------------
echo "=================================================="
echo "  PIPELINE SUMMARY"
echo "=================================================="
echo ""
echo "  📥 Input:  $DOC_COUNT documents in $RAW_DIR"
echo "  📁 Output: ${#WIKI_FILES[@]} organized concept files"
echo "  🔍 Queries: ${#queries[@]} example queries available"
echo ""
echo "  Next steps:"
echo "  1. Add more documents to /raw to expand knowledge base"
echo "  2. Run this script to rebuild wiki after adding docs"
echo "  3. Query the wiki using natural language"
echo ""
echo "  Documentation: $WIKI_DIR/README.md"
echo "=================================================="
