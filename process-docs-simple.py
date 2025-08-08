#!/usr/bin/env python3
"""
Simple AI-powered documentation processor for testing and debugging.
"""

import json
import requests
import re
from pathlib import Path
from datetime import datetime
import argparse
from utils import (
    truncate_content, 
    is_safe_ai_prompt, 
    sanitize_filename, 
    ai_rate_limiter,
    logger
)

class SimpleAIProcessor:
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/generate"
        self.model = "llama3.2:1b"
        self.documentation_path = Path(__file__).parent / "documentation"
        self.crawls_path = self.documentation_path / "crawls"
    
    def make_ai_request(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Make a synchronous request to Ollama."""
        # Security checks
        if not is_safe_ai_prompt(prompt):
            logger.warning("Unsafe AI prompt rejected")
            return ""
        
        # Rate limiting
        if not ai_rate_limiter.can_make_request():
            wait_time = ai_rate_limiter.wait_time()
            logger.info(f"Rate limited, waiting {wait_time:.1f} seconds")
            import time
            time.sleep(wait_time)
            if not ai_rate_limiter.can_make_request():
                logger.error("Still rate limited after wait")
                return ""
        
        # Truncate prompt for safety
        safe_prompt = truncate_content(prompt, max_length=8000)
        
        payload = {
            "model": self.model,
            "prompt": safe_prompt,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature
            }
        }
        
        try:
            response = requests.post(self.ollama_url, json=payload, timeout=60)
            response.raise_for_status()  # Raise exception for HTTP errors
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result.get("response", "").strip()
                
                # Truncate response for safety
                safe_response = truncate_content(ai_response, max_length=20000)
                return safe_response
            else:
                logger.error(f"AI request failed with status {response.status_code}")
                print(f"❌ AI request failed with status {response.status_code}")
                return ""
        except requests.exceptions.Timeout:
            logger.error("AI request timed out")
            print("❌ AI request timed out")
            return ""
        except requests.exceptions.RequestException as e:
            logger.error(f"AI request network error: {e}")
            print(f"❌ AI request network error: {e}")
            return ""
        except Exception as e:
            logger.error(f"Unexpected error in AI request: {e}")
            print(f"❌ Unexpected error making AI request: {e}")
            return ""
    
    def clean_content(self, raw_content: str) -> str:
        """Clean raw content using AI."""
        print("    🧹 Cleaning content with AI...")
        
        # Extract just the main content part and truncate for safety
        content_match = re.search(r'## Content\n\n(.*)', raw_content, re.DOTALL)
        if content_match:
            main_content = content_match.group(1)
        else:
            main_content = raw_content
        
        # Truncate content for processing safety
        main_content = truncate_content(main_content, max_length=3000)
        
        prompt = f"""Clean this documentation content by removing:
- Navigation menus and breadcrumbs
- Headers and footers
- "Search", "Login", "Sign up" buttons
- Repetitive navigation elements
- Cookie notices and ads

Keep only the actual documentation content. Make it clean and readable:

{main_content[:3000]}

Return only the cleaned content:"""
        
        cleaned = self.make_ai_request(prompt, max_tokens=2000, temperature=0.1)
        return cleaned if cleaned else main_content
    
    def extract_metadata(self, content: str, url: str) -> dict:
        """Extract metadata about the documentation."""
        print("    🔍 Extracting metadata...")
        
        prompt = f"""Analyze this documentation and extract information as JSON:

URL: {url}
Content: {content[:2000]}

Extract:
- product_name: What product/service is documented (e.g., "Anthropic API", "Claude", "OpenAI GPT")
- doc_type: Type of documentation (e.g., "API reference", "quickstart", "user guide")
- main_topics: List of 3-5 main topics (e.g., ["authentication", "API calls", "rate limits"])
- difficulty_level: "beginner", "intermediate", or "advanced"

Return only valid JSON:"""
        
        response = self.make_ai_request(prompt, max_tokens=500, temperature=0.1)
        
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                metadata = json.loads(json_match.group(0))
                return metadata
        except:
            pass
        
        # Fallback
        return {
            "product_name": "Unknown",
            "doc_type": "documentation", 
            "main_topics": ["general"],
            "difficulty_level": "intermediate"
        }
    
    def detect_version(self, content: str) -> dict:
        """Detect version information."""
        print("    🔖 Detecting version info...")
        
        prompt = f"""Find version information in this text:

{content[:2000]}

Look for API versions, software versions, dates. Return as JSON:
{{
  "api_version": "found version or null",
  "software_version": "found version or null", 
  "last_updated": "found date or null"
}}

Return only JSON:"""
        
        response = self.make_ai_request(prompt, max_tokens=300, temperature=0.1)
        
        try:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
        except:
            pass
        
        return {
            "api_version": None,
            "software_version": None,
            "last_updated": None
        }
    
    def create_summary(self, content: str, metadata: dict) -> str:
        """Create a summary of the documentation."""
        print("    📝 Creating summary...")
        
        prompt = f"""Create a helpful summary of this documentation:

Product: {metadata.get('product_name', 'Unknown')}
Type: {metadata.get('doc_type', 'Unknown')}
Content: {content[:2000]}

Write a 2-3 paragraph summary explaining:
1. What this documentation covers
2. Who should read it
3. Key things you can learn

Make it helpful for someone deciding whether to read this documentation:"""
        
        summary = self.make_ai_request(prompt, max_tokens=800, temperature=0.3)
        return summary if summary else "Summary unavailable."
    
    def process_crawl(self, crawl_folder: Path):
        """Process a crawl folder."""
        print(f"🤖 Processing crawl: {crawl_folder.name}")
        
        # Load metadata
        metadata_file = crawl_folder / "metadata.json"
        if not metadata_file.exists():
            print(f"❌ No metadata found")
            return
        
        with open(metadata_file, 'r') as f:
            crawl_metadata = json.load(f)
        
        # Create folders
        cleaned_folder = crawl_folder / "cleaned"
        summaries_folder = crawl_folder / "summaries"
        cleaned_folder.mkdir(exist_ok=True)
        summaries_folder.mkdir(exist_ok=True)
        
        # Process pages
        pages_folder = crawl_folder / "pages"
        if not pages_folder.exists():
            print("❌ No pages folder found")
            return
        
        page_files = sorted(list(pages_folder.glob("*.md")))
        processed_pages = []
        
        for page_file in page_files:
            print(f"  📄 Processing {page_file.name}")
            
            # Read content
            with open(page_file, 'r', encoding='utf-8') as f:
                raw_content = f.read()
            
            # Stage 1: Clean
            cleaned_content = self.clean_content(raw_content)
            
            # Save cleaned content with safe filename
            safe_filename = sanitize_filename(page_file.name)
            cleaned_file = cleaned_folder / safe_filename
            with open(cleaned_file, 'w', encoding='utf-8') as f:
                # Truncate content before saving
                safe_content = truncate_content(cleaned_content, max_length=50000)
                f.write(safe_content)
            
            # Stage 2: Extract metadata
            content_metadata = self.extract_metadata(cleaned_content, crawl_metadata['url'])
            version_info = self.detect_version(cleaned_content)
            
            # Stage 3: Create summary
            summary = self.create_summary(cleaned_content, content_metadata)
            
            # Save summary with safe filename
            safe_stem = sanitize_filename(page_file.stem)
            summary_file = summaries_folder / f"{safe_stem}_summary.md"
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write(f"# {content_metadata.get('product_name', 'Unknown')} Documentation\n\n")
                f.write(f"**Type:** {content_metadata.get('doc_type', 'Unknown')}\n")
                f.write(f"**Topics:** {', '.join(content_metadata.get('main_topics', []))}\n")
                f.write(f"**Level:** {content_metadata.get('difficulty_level', 'Unknown')}\n\n")
                
                if version_info.get('api_version'):
                    f.write(f"**API Version:** {version_info['api_version']}\n")
                if version_info.get('software_version'):
                    f.write(f"**Software Version:** {version_info['software_version']}\n")
                if version_info.get('last_updated'):
                    f.write(f"**Last Updated:** {version_info['last_updated']}\n")
                
                f.write("\n## Summary\n\n")
                f.write(summary)
            
            processed_pages.append({
                "file": page_file.name,
                "metadata": content_metadata,
                "version_info": version_info,
                "summary": summary
            })
        
        # Update crawl metadata
        crawl_metadata['ai_processed'] = True
        crawl_metadata['ai_processing_date'] = datetime.now().isoformat()
        crawl_metadata['processed_pages'] = len(processed_pages)
        
        if processed_pages:
            main_product = processed_pages[0]['metadata'].get('product_name', 'Unknown')
            crawl_metadata['ai_analysis'] = {
                "main_product": main_product,
                "version_info": processed_pages[0]['version_info']
            }
        
        # Save updated metadata
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(crawl_metadata, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Completed processing {len(processed_pages)} pages")
    
    def update_library(self):
        """Update the master library.md file."""
        print("📚 Updating master library...")
        
        library_file = self.documentation_path / "library.md"
        
        # Collect all processed crawls
        processed_crawls = []
        
        for crawl_folder in self.crawls_path.iterdir():
            if crawl_folder.is_dir():
                metadata_file = crawl_folder / "metadata.json"
                if metadata_file.exists():
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                    
                    if metadata.get('ai_processed', False):
                        processed_crawls.append({
                            "folder": crawl_folder.name,
                            "metadata": metadata
                        })
        
        # Sort by processing date
        processed_crawls.sort(key=lambda x: x['metadata'].get('ai_processing_date', ''), reverse=True)
        
        # Generate library content
        content = []
        content.append("# 📚 Documentation Library")
        content.append("")
        content.append("AI-processed documentation collection with intelligent analysis and organization.")
        content.append("")
        content.append(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        content.append(f"**Total Collections:** {len(processed_crawls)}")
        content.append("")
        content.append("## Collections")
        content.append("")
        
        for crawl in processed_crawls:
            metadata = crawl['metadata']
            ai_analysis = metadata.get('ai_analysis', {})
            
            content.append(f"### {ai_analysis.get('main_product', metadata.get('domain', 'Unknown'))}")
            content.append("")
            content.append(f"**📁 Folder:** `{crawl['folder']}`")
            content.append(f"**🌐 Source:** {metadata.get('url', 'Unknown')}")
            content.append(f"**📅 Crawled:** {metadata.get('crawl_date', 'Unknown')[:10]}")
            content.append(f"**📄 Pages:** {metadata.get('processed_pages', metadata.get('page_count', 0))}")
            
            version_info = ai_analysis.get('version_info', {})
            if version_info.get('api_version'):
                content.append(f"**🔖 API Version:** {version_info['api_version']}")
            if version_info.get('software_version'):
                content.append(f"**🔖 Software Version:** {version_info['software_version']}")
            if version_info.get('last_updated'):
                content.append(f"**📅 Last Updated:** {version_info['last_updated']}")
            
            content.append("")
            content.append(f"📖 **Browse:** `./browse-docs.py --details {crawl['folder']}`")
            content.append(f"🤖 **AI Summary:** `cat documentation/crawls/{crawl['folder']}/summaries/*_summary.md`")
            content.append("")
            content.append("---")
            content.append("")
        
        # Write library file
        with open(library_file, 'w', encoding='utf-8') as f:
            f.write("\n".join(content))
        
        print(f"✅ Updated library with {len(processed_crawls)} collections")


def main():
    parser = argparse.ArgumentParser(description="Simple AI documentation processor")
    parser.add_argument("--crawl", help="Process specific crawl folder")
    parser.add_argument("--update-library", action="store_true", help="Update master library")
    parser.add_argument("--all", action="store_true", help="Process all unprocessed crawls")
    
    args = parser.parse_args()
    
    processor = SimpleAIProcessor()
    
    if args.crawl:
        crawl_folder = processor.crawls_path / args.crawl
        if crawl_folder.exists():
            processor.process_crawl(crawl_folder)
        else:
            print(f"❌ Crawl folder not found: {args.crawl}")
    elif args.all:
        # Process all unprocessed crawls
        for crawl_folder in processor.crawls_path.iterdir():
            if crawl_folder.is_dir():
                metadata_file = crawl_folder / "metadata.json"
                if metadata_file.exists():
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                    
                    if not metadata.get('ai_processed', False):
                        processor.process_crawl(crawl_folder)
    
    if args.update_library or args.all or args.crawl:
        processor.update_library()
    
    if not any([args.crawl, args.all, args.update_library]):
        print("Usage:")
        print("  python3 process-docs-simple.py --crawl <crawl_folder>")
        print("  python3 process-docs-simple.py --all")
        print("  python3 process-docs-simple.py --update-library")


if __name__ == "__main__":
    main()