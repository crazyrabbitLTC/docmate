#!/usr/bin/env python3
"""
Documentation crawler script using Firecrawl API.
Automatically saves crawled documentation to the documentation folder structure.
"""

import os
import json
import requests
import time
from pathlib import Path
from urllib.parse import urlparse
import argparse
from datetime import datetime

# Configuration
FIRECRAWL_API_BASE = "http://localhost:3002"
DOCUMENTATION_BASE_PATH = Path(__file__).parent / "documentation"
CRAWLS_PATH = DOCUMENTATION_BASE_PATH / "crawls"
INDEX_FILE = DOCUMENTATION_BASE_PATH / "index.json"

def ensure_directories():
    """Ensure all required directories exist."""
    CRAWLS_PATH.mkdir(parents=True, exist_ok=True)
    
def load_crawls_index():
    """Load the crawls index file."""
    if INDEX_FILE.exists():
        with open(INDEX_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"crawls": []}

def save_crawls_index(index_data):
    """Save the crawls index file."""
    with open(INDEX_FILE, 'w', encoding='utf-8') as f:
        json.dump(index_data, f, indent=2, ensure_ascii=False)

def get_domain_folder(url):
    """Extract domain name for folder organization."""
    parsed = urlparse(url)
    domain = parsed.netloc.replace('www.', '')
    return domain

def save_crawl_result(url, result, format_type="markdown"):
    """Save crawl result to organized folder structure."""
    domain = get_domain_folder(url)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Create crawl session folder
    crawl_folder = CRAWLS_PATH / f"{domain}_{timestamp}"
    crawl_folder.mkdir(parents=True, exist_ok=True)
    
    # Create subfolders
    pages_folder = crawl_folder / "pages"
    raw_folder = crawl_folder / "raw"
    pages_folder.mkdir(exist_ok=True)
    raw_folder.mkdir(exist_ok=True)
    
    # Save raw data
    raw_file = raw_folder / "response.json"
    with open(raw_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    # Count pages and prepare metadata
    page_count = 0
    crawl_metadata = {
        "url": url,
        "domain": domain,
        "timestamp": timestamp,
        "crawl_date": datetime.now().isoformat(),
        "format": format_type,
        "page_count": 0,
        "status": "completed"
    }
    
    # Save processed markdown
    if isinstance(result, dict) and 'data' in result:
        if isinstance(result['data'], list):
            # Multiple pages crawled
            for i, page in enumerate(result['data']):
                if 'markdown' in page:
                    filename = f"page_{i+1:03d}.md"
                    processed_file = pages_folder / filename
                    with open(processed_file, 'w', encoding='utf-8') as f:
                        title = page.get('metadata', {}).get('title', 'Untitled')
                        source_url = page.get('metadata', {}).get('sourceURL', url)
                        f.write(f"# {title}\n\n")
                        f.write(f"**Source:** {source_url}\n")
                        f.write(f"**Crawl Date:** {crawl_metadata['crawl_date']}\n\n")
                        f.write("---\n\n")
                        f.write(page['markdown'])
                    page_count += 1
        elif 'markdown' in result['data']:
            # Single page scraped
            filename = f"page_001.md"
            processed_file = pages_folder / filename
            with open(processed_file, 'w', encoding='utf-8') as f:
                title = result['data'].get('metadata', {}).get('title', 'Untitled')
                source_url = result['data'].get('metadata', {}).get('sourceURL', url)
                f.write(f"# {title}\n\n")
                f.write(f"**Source:** {source_url}\n")
                f.write(f"**Crawl Date:** {crawl_metadata['crawl_date']}\n\n")
                f.write("---\n\n")
                f.write(result['data']['markdown'])
            page_count = 1
    
    # Update metadata with page count
    crawl_metadata["page_count"] = page_count
    
    # Save crawl metadata
    metadata_file = crawl_folder / "metadata.json"
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump(crawl_metadata, f, indent=2, ensure_ascii=False)
    
    # Update index
    index_data = load_crawls_index()
    index_data["crawls"].append(crawl_metadata)
    save_crawls_index(index_data)
    
    print(f"✅ Saved documentation from {url} to {crawl_folder}")
    print(f"📊 Pages scraped: {page_count}")
    return crawl_folder

def scrape_url(url, format_type="markdown"):
    """Scrape a single URL."""
    endpoint = f"{FIRECRAWL_API_BASE}/v1/scrape"
    payload = {
        "url": url,
        "formats": [format_type],
        "onlyMainContent": True
    }
    
    try:
        response = requests.post(endpoint, json=payload)
        response.raise_for_status()
        result = response.json()
        
        if result.get('success'):
            return save_crawl_result(url, result)
        else:
            print(f"❌ Scraping failed: {result.get('error', 'Unknown error')}")
            return None
            
    except Exception as e:
        print(f"❌ Error scraping {url}: {e}")
        return None

def crawl_site(url, max_pages=50, format_type="markdown"):
    """Crawl an entire site."""
    endpoint = f"{FIRECRAWL_API_BASE}/v1/crawl"
    payload = {
        "url": url,
        "limit": max_pages,
        "scrapeOptions": {
            "formats": [format_type],
            "onlyMainContent": True
        }
    }
    
    try:
        # Start crawl
        response = requests.post(endpoint, json=payload)
        response.raise_for_status()
        result = response.json()
        
        if not result.get('success'):
            print(f"❌ Crawl failed to start: {result.get('error', 'Unknown error')}")
            return None
            
        job_id = result['id']
        print(f"🚀 Started crawl job {job_id} for {url}")
        
        # Poll for completion
        status_endpoint = f"{FIRECRAWL_API_BASE}/v1/crawl/{job_id}"
        
        while True:
            status_response = requests.get(status_endpoint)
            status_response.raise_for_status()
            status_result = status_response.json()
            
            status = status_result.get('status')
            print(f"📊 Crawl status: {status}")
            
            if status == 'completed':
                return save_crawl_result(url, status_result)
            elif status == 'failed':
                print(f"❌ Crawl failed: {status_result.get('error', 'Unknown error')}")
                return None
            
            time.sleep(5)  # Wait 5 seconds before checking again
            
    except Exception as e:
        print(f"❌ Error crawling {url}: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Crawl documentation sites using Firecrawl")
    parser.add_argument("url", help="URL to scrape or crawl")
    parser.add_argument("--crawl", action="store_true", help="Crawl entire site (default: single page scrape)")
    parser.add_argument("--max-pages", type=int, default=50, help="Maximum pages to crawl (default: 50)")
    parser.add_argument("--format", default="markdown", choices=["markdown", "html"], help="Output format")
    parser.add_argument("--ai-process", action="store_true", help="Automatically process with AI after crawling")
    
    args = parser.parse_args()
    
    print("🔧 Setting up documentation directories...")
    ensure_directories()
    
    print(f"🌐 {'Crawling' if args.crawl else 'Scraping'} {args.url}")
    
    if args.crawl:
        result = crawl_site(args.url, args.max_pages, args.format)
    else:
        result = scrape_url(args.url, args.format)
    
    if result:
        print(f"✅ Documentation saved successfully!")
        print(f"📁 Saved to: {result}")
        
        if args.ai_process:
            print("\n🤖 Starting AI processing...")
            import subprocess
            import sys
            
            # Get the crawl folder name from the result path
            crawl_folder_name = result.name
            
            try:
                # Run AI processing
                cmd = [sys.executable, "process-docs-simple.py", "--crawl", crawl_folder_name]
                subprocess.run(cmd, check=True)
                print("✅ AI processing completed!")
                print("📚 Library updated automatically")
            except subprocess.CalledProcessError as e:
                print(f"❌ AI processing failed: {e}")
            except FileNotFoundError:
                print("❌ AI processor not found. Make sure process-docs-simple.py exists.")
    else:
        print("❌ Documentation collection failed")

if __name__ == "__main__":
    main()