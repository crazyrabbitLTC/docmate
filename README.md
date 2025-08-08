# AI-Enhanced Documentation Crawler

A self-hosted Firecrawl setup with AI-powered processing for collecting, cleaning, and intelligently organizing documentation from websites.

## Quick Start

1. **One-time setup:**
   ```bash
   ./setup.sh
   ```

2. **Use DocMate CLI anywhere:**
   ```bash
   # Crawl and process any documentation site  
   docmate https://docs.openai.com
   
   # Full site crawl with AI processing
   docmate https://docs.anthropic.com --full
   
   # Crawl with custom page limits
   docmate https://docs.example.com --full --max-pages 100
   ```

3. **Browse and manage documentation:**
   ```bash
   # List all collected documentation
   docmate --list
   
   # View master library with AI summaries
   docmate --library
   
   # Browse specific documentation collection
   docmate --browse docs.example.com_20250808_123456
   
   # Read specific page from a collection
   docmate --browse docs.example.com_20250808_123456 --read 1
   ```

4. **System management:**
   ```bash
   # Check system status
   docmate --status
   
   # Update AI models
   docmate --update-models
   
   # Process existing crawls with AI
   docmate --process docs.example.com_20250808_123456
   docmate --process-all
   
   # Get help
   docmate --help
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