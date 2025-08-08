#!/usr/bin/env python3
"""
Simple test script that doesn't require Docker - uses requests directly
to test web scraping functionality as a fallback.
"""

import requests
import json
from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime
import re

def clean_html_to_text(html_content):
    """Convert HTML to readable text (basic implementation)"""
    # Remove script and style elements
    html_content = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL)
    html_content = re.sub(r'<style[^>]*>.*?</style>', '', html_content, flags=re.DOTALL)
    
    # Remove HTML tags
    html_content = re.sub(r'<[^>]+>', ' ', html_content)
    
    # Clean up whitespace
    html_content = re.sub(r'\s+', ' ', html_content)
    
    return html_content.strip()

def simple_scrape_test(url):
    """Simple scrape test without Firecrawl"""
    try:
        print(f"🌐 Testing simple scrape of {url}")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (compatible; DocumentationCrawler/1.0)'
        }
        
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # Get domain for folder organization
        domain = urlparse(url).netloc.replace('www.', '')
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create crawl session folder
        crawl_folder = Path("documentation/crawls") / f"{domain}_{timestamp}"
        pages_folder = crawl_folder / "pages"
        raw_folder = crawl_folder / "raw"
        
        crawl_folder.mkdir(parents=True, exist_ok=True)
        pages_folder.mkdir(exist_ok=True)
        raw_folder.mkdir(exist_ok=True)
        
        # Save raw HTML
        html_file = raw_folder / "source.html"
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        # Convert to basic text
        text_content = clean_html_to_text(response.text)
        
        # Save as basic markdown
        md_file = pages_folder / "page_001.md"
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(f"# Documentation from {domain}\n\n")
            f.write(f"**Source:** {url}\n")
            f.write(f"**Scraped:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("---\n\n")
            f.write("## Content\n\n")
            f.write(text_content[:5000])  # Limit to first 5000 chars
            if len(text_content) > 5000:
                f.write("\n\n[Content truncated...]")
        
        # Create metadata
        metadata = {
            "url": url,
            "domain": domain,
            "timestamp": timestamp,
            "crawl_date": datetime.now().isoformat(),
            "format": "simple_scrape",
            "page_count": 1,
            "status": "completed"
        }
        
        metadata_file = crawl_folder / "metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Simple scrape successful!")
        print(f"📁 Saved to: {crawl_folder}")
        print(f"📊 Pages scraped: 1")
        
        return True
        
    except Exception as e:
        print(f"❌ Simple scrape failed: {e}")
        return False

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        url = sys.argv[1]
        ai_process = len(sys.argv) > 2 and sys.argv[2] == "--ai-process"
    else:
        url = "https://docs.firecrawl.dev/"
        ai_process = False
    
    success = simple_scrape_test(url)
    if success:
        print("\n📚 Basic scraping works! This confirms the folder structure.")
        
        if ai_process:
            print("\n🤖 Starting AI processing...")
            import subprocess
            
            # Get the latest crawl folder
            from pathlib import Path
            crawls_path = Path("documentation/crawls")
            crawl_folders = sorted([f for f in crawls_path.iterdir() if f.is_dir()], 
                                 key=lambda x: x.stat().st_mtime, reverse=True)
            
            if crawl_folders:
                latest_crawl = crawl_folders[0].name
                try:
                    subprocess.run([sys.executable, "process-docs-simple.py", "--crawl", latest_crawl], check=True)
                    print("✅ AI processing completed!")
                except subprocess.CalledProcessError as e:
                    print(f"❌ AI processing failed: {e}")
        
        print("💡 Once Firecrawl Docker is running, use ./crawl-docs.py for better results.")
    else:
        print("\n❌ Basic scraping failed. Check network connectivity.")
    