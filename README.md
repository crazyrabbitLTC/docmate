# AI-Enhanced Documentation Crawler

A self-hosted Firecrawl setup with AI-powered processing for collecting, cleaning, and intelligently organizing documentation from websites.

## Quick Start

1. **Start Firecrawl services:**
   ```bash
   ./start-firecrawl.sh
   ```

2. **Crawl documentation:**
   ```bash
   # Simple scrape for testing (no Firecrawl needed)
   ./test-simple.py https://docs.example.com --ai-process
   
   # Scrape with Firecrawl
   ./crawl-docs.py https://docs.example.com --ai-process
   
   # Crawl entire site with AI processing
   ./crawl-docs.py https://docs.example.com --crawl --ai-process
   
   # Crawl with custom limits
   ./crawl-docs.py https://docs.example.com --crawl --max-pages 100 --ai-process
   ```

3. **AI Processing (manual):**
   ```bash
   # Process specific crawl with AI
   ./process-docs-simple.py --crawl docs.example.com_20250808_123456
   
   # Process all unprocessed crawls
   ./process-docs-simple.py --all
   
   # Update master library
   ./process-docs-simple.py --update-library
   ```

4. **Browse collected documentation:**
   ```bash
   # List all crawls
   ./browse-docs.py --list
   
   # View specific crawl details
   ./browse-docs.py --details docs.example.com_20250808_123456
   
   # Read a specific page from a crawl
   ./browse-docs.py --details docs.example.com_20250808_123456 --read 1
   
   # View master library
   cat documentation/library.md
   
   # View AI summary
   cat documentation/crawls/*/summaries/*_summary.md
   ```

5. **Stop services when done:**
   ```bash
   ./stop-firecrawl.sh
   ```

## Improved Folder Structure

```
├── firecrawl/              # Firecrawl self-hosted setup
├── documentation/          # Collected documentation
│   ├── crawls/            # Individual crawl sessions
│   │   ├── docs.example.com_20250808_123456/
│   │   │   ├── metadata.json     # Crawl information
│   │   │   ├── pages/            # All scraped pages
│   │   │   │   ├── page_001.md
│   │   │   │   └── page_002.md
│   │   │   └── raw/              # Raw API responses
│   │   └── another.site_20250808_130000/
│   └── index.json         # Searchable index of all crawls
├── crawl-docs.py          # Documentation crawler script
├── browse-docs.py         # Browse collected docs
├── start-firecrawl.sh     # Start services
└── stop-firecrawl.sh      # Stop services
```

## Features

✅ **AI-Powered Processing** - Intelligent content cleaning and analysis  
✅ **Version Detection** - Automatic API and software version identification  
✅ **Smart Summaries** - AI-generated documentation summaries  
✅ **Master Library** - Centralized documentation index with metadata  
✅ **Individual crawl sessions** - Each crawl in its own organized folder  
✅ **Clean markdown output** - AI-cleaned content with metadata  
✅ **Batch processing** - Crawl entire sites efficiently  
✅ **Raw data preservation** - Keep original API responses  
✅ **Easy browsing** - Browse and search collected documentation  
✅ **Local AI** - Uses Ollama for privacy and no API costs  

## AI Processing Pipeline

### Stage 1: Content Cleaning
- Removes navigation, headers, footers, ads
- Extracts pure documentation content
- Preserves structure and formatting

### Stage 2: Metadata & Version Detection  
- Identifies product/service being documented
- Detects API and software versions
- Classifies documentation type (API reference, guide, tutorial)
- Extracts key topics and difficulty level

### Stage 3: Analysis & Summarization
- Generates comprehensive page summaries
- Creates navigation guides for multi-page documentation
- Identifies key learning outcomes and prerequisites

### Stage 4: Library Management
- Maintains master documentation library
- Tracks versions and changes over time
- Provides searchable index of all collections

## Requirements

### AI Processing
- **Ollama** installed and running (latest version)
- **Python 3.8+** with virtual environment
- **Models**: Llama 3.2 (1B, 3B) via Ollama
- **RAM**: 4GB+ for 1B model, 8GB+ for 3B model

### Firecrawl (optional, for advanced crawling)  
- **Docker** and **Docker Compose**
- **2GB+ RAM** for containers

### Installation
```bash
# Install Ollama
brew install ollama
brew services start ollama

# Pull AI models
ollama pull llama3.2:1b
ollama pull llama3.2:3b

# Set up Python environment
python3 -m venv venv
source venv/bin/activate
pip install aiohttp requests
```

## Configuration

The crawler automatically creates organized crawl sessions in `documentation/crawls/`. Each crawl is self-contained with metadata, pages, and raw data.

- **AI settings**: `ai_config.json` (model selection, parameters)
- **Firecrawl settings**: `firecrawl/.env` (optional, for advanced crawling)