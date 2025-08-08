#!/usr/bin/env python3
"""
Browse and manage collected documentation.
"""

import json
from pathlib import Path
from datetime import datetime
import argparse

DOCUMENTATION_PATH = Path(__file__).parent / "documentation"
CRAWLS_PATH = DOCUMENTATION_PATH / "crawls"

def list_crawls():
    """List all available crawls."""
    if not CRAWLS_PATH.exists():
        print("📂 No crawls found.")
        return
    
    crawl_folders = [f for f in CRAWLS_PATH.iterdir() if f.is_dir()]
    crawl_folders.sort(key=lambda x: x.name, reverse=True)  # Most recent first
    
    if not crawl_folders:
        print("📂 No crawls found.")
        return
    
    print(f"📚 Found {len(crawl_folders)} crawl sessions:\n")
    
    for crawl_folder in crawl_folders:
        metadata_file = crawl_folder / "metadata.json"
        if metadata_file.exists():
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
            
            pages_count = metadata.get('page_count', 0)
            domain = metadata.get('domain', 'Unknown')
            crawl_date = metadata.get('crawl_date', '')
            
            # Format date
            if crawl_date:
                try:
                    date_obj = datetime.fromisoformat(crawl_date.replace('Z', '+00:00'))
                    formatted_date = date_obj.strftime('%Y-%m-%d %H:%M')
                except:
                    formatted_date = crawl_date[:16]
            else:
                formatted_date = 'Unknown'
            
            print(f"🌐 {domain}")
            print(f"   📁 Folder: {crawl_folder.name}")
            print(f"   📅 Date: {formatted_date}")
            print(f"   📄 Pages: {pages_count}")
            print(f"   🔗 URL: {metadata.get('url', 'Unknown')}")
            print()
        else:
            print(f"📁 {crawl_folder.name} (no metadata)")
            print()

def show_crawl_details(crawl_name):
    """Show details of a specific crawl."""
    crawl_folder = CRAWLS_PATH / crawl_name
    
    if not crawl_folder.exists():
        print(f"❌ Crawl '{crawl_name}' not found.")
        return
    
    metadata_file = crawl_folder / "metadata.json"
    pages_folder = crawl_folder / "pages"
    
    if not metadata_file.exists():
        print(f"❌ No metadata found for '{crawl_name}'.")
        return
    
    with open(metadata_file, 'r') as f:
        metadata = json.load(f)
    
    print(f"📊 Crawl Details: {crawl_name}")
    print("=" * 50)
    print(f"🌐 Domain: {metadata.get('domain')}")
    print(f"🔗 URL: {metadata.get('url')}")
    print(f"📅 Date: {metadata.get('crawl_date')}")
    print(f"📄 Pages: {metadata.get('page_count')}")
    print(f"🎯 Format: {metadata.get('format')}")
    print(f"✅ Status: {metadata.get('status')}")
    print()
    
    if pages_folder.exists():
        pages = list(pages_folder.glob("*.md"))
        pages.sort()
        
        if pages:
            print(f"📄 Available Pages ({len(pages)}):")
            for i, page in enumerate(pages, 1):
                print(f"   {i:2d}. {page.name}")
            print()
            print("💡 Use --read <page_number> to view a specific page")
        else:
            print("📄 No markdown pages found.")
    else:
        print("📄 No pages folder found.")

def read_page(crawl_name, page_number):
    """Read a specific page from a crawl."""
    crawl_folder = CRAWLS_PATH / crawl_name
    pages_folder = crawl_folder / "pages"
    
    if not pages_folder.exists():
        print(f"❌ No pages found in '{crawl_name}'.")
        return
    
    pages = sorted(list(pages_folder.glob("*.md")))
    
    if page_number < 1 or page_number > len(pages):
        print(f"❌ Page {page_number} not found. Available pages: 1-{len(pages)}")
        return
    
    page_file = pages[page_number - 1]
    
    print(f"📖 Reading: {page_file.name}")
    print("=" * 60)
    
    with open(page_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Limit output for readability
    if len(content) > 2000:
        print(content[:2000])
        print("\n[Content truncated - file continues...]")
        print(f"💡 Full file: {page_file}")
    else:
        print(content)

def main():
    parser = argparse.ArgumentParser(description="Browse collected documentation")
    parser.add_argument("--list", "-l", action="store_true", help="List all crawls")
    parser.add_argument("--details", "-d", help="Show details of a specific crawl")
    parser.add_argument("--read", "-r", type=int, help="Read a specific page (use with --details)")
    
    args = parser.parse_args()
    
    if args.details:
        if args.read:
            read_page(args.details, args.read)
        else:
            show_crawl_details(args.details)
    else:
        list_crawls()

if __name__ == "__main__":
    main()