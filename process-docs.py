#!/usr/bin/env python3
"""
AI-powered documentation processor.
Cleans, analyzes, and organizes crawled documentation using local and cloud AI models.
"""

import json
import requests
import asyncio
import aiohttp
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
import argparse
import os

class AIProcessor:
    def __init__(self, config_path: Path = None):
        """Initialize the AI processor with configuration."""
        if config_path is None:
            config_path = Path(__file__).parent / "ai_config.json"
        
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.documentation_path = Path(__file__).parent / "documentation"
        self.crawls_path = self.documentation_path / "crawls"
        self.library_file = self.documentation_path / "library.md"
        self.search_index_file = self.documentation_path / "search_index.json"
    
    async def make_ai_request(self, provider: str, model: str, prompt: str, 
                            max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Make an AI request to the specified provider."""
        if provider == "ollama":
            return await self._make_ollama_request(model, prompt, max_tokens, temperature)
        elif provider == "openai":
            return await self._make_openai_request(model, prompt, max_tokens, temperature)
        else:
            raise ValueError(f"Unknown provider: {provider}")
    
    async def _make_ollama_request(self, model: str, prompt: str, 
                                 max_tokens: int, temperature: float) -> str:
        """Make a request to Ollama."""
        url = f"{self.config['ai_providers']['ollama']['base_url']}/api/generate"
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature
            }
        }
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(url, json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get("response", "")
                    else:
                        print(f"Ollama request failed with status {response.status}")
                        return ""
            except Exception as e:
                print(f"Error making Ollama request: {e}")
                return ""
    
    async def _make_openai_request(self, model: str, prompt: str, 
                                 max_tokens: int, temperature: float) -> str:
        """Make a request to OpenAI API (fallback)."""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            print("OpenAI API key not found in environment variables")
            return ""
        
        url = f"{self.config['ai_providers']['openai']['base_url']}/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(url, json=payload, headers=headers) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result["choices"][0]["message"]["content"]
                    else:
                        print(f"OpenAI request failed with status {response.status}")
                        return ""
            except Exception as e:
                print(f"Error making OpenAI request: {e}")
                return ""
    
    def get_ai_config_for_stage(self, stage: str) -> Dict[str, Any]:
        """Get AI configuration for a processing stage."""
        stage_config = self.config["processing_stages"][stage]
        provider = stage_config["provider"]
        model_tier = stage_config["model_tier"]
        model = self.config["ai_providers"][provider]["models"][model_tier]
        
        return {
            "provider": provider,
            "model": model,
            "max_tokens": stage_config["max_tokens"],
            "temperature": stage_config["temperature"]
        }
    
    async def clean_content(self, raw_content: str) -> str:
        """Stage 1: Clean raw content using AI."""
        config = self.get_ai_config_for_stage("content_cleaning")
        
        prompt = f"""Clean this documentation content by removing navigation elements, headers, footers, ads, and other non-content elements. Keep only the main documentation content. Preserve the structure and formatting of the actual documentation:

{raw_content}

Return only the cleaned documentation content without any explanation:"""
        
        cleaned = await self.make_ai_request(
            config["provider"], config["model"], prompt,
            config["max_tokens"], config["temperature"]
        )
        
        return cleaned.strip() if cleaned else raw_content
    
    async def extract_metadata(self, content: str, url: str) -> Dict[str, Any]:
        """Stage 2: Extract metadata and classify content."""
        config = self.get_ai_config_for_stage("metadata_extraction")
        
        prompt = f"""Analyze this documentation content and extract metadata in JSON format:

URL: {url}
Content: {content[:2000]}...

Extract:
1. product_name: What product/service is documented
2. doc_type: API reference, user guide, tutorial, quickstart, etc.
3. main_topics: List of 3-5 main topics covered
4. difficulty_level: beginner, intermediate, advanced
5. estimated_read_time: in minutes
6. last_updated_indicators: Any dates or version info found

Return only valid JSON:"""
        
        response = await self.make_ai_request(
            config["provider"], config["model"], prompt,
            config["max_tokens"], config["temperature"]
        )
        
        try:
            metadata = json.loads(response)
            return metadata
        except json.JSONDecodeError:
            return {
                "product_name": "Unknown",
                "doc_type": "documentation",
                "main_topics": [],
                "difficulty_level": "intermediate",
                "estimated_read_time": 10,
                "last_updated_indicators": []
            }
    
    async def detect_version(self, content: str, url: str) -> Dict[str, str]:
        """Stage 2b: Detect version information."""
        config = self.get_ai_config_for_stage("version_detection")
        
        prompt = f"""Analyze this documentation to detect version information:

URL: {url}
Content: {content[:3000]}...

Look for:
1. API version numbers (v1, v2, version 3.2, etc.)
2. Software version numbers (2.1.0, v4.5, etc.)
3. Release dates or "last updated" information
4. Version-specific features or changes mentioned

Return JSON with:
- api_version: detected API version or null
- software_version: detected software version or null  
- last_updated: detected update date or null
- version_confidence: high/medium/low confidence in detection

Return only valid JSON:"""
        
        response = await self.make_ai_request(
            config["provider"], config["model"], prompt,
            config["max_tokens"], config["temperature"]
        )
        
        try:
            version_info = json.loads(response)
            return version_info
        except json.JSONDecodeError:
            return {
                "api_version": None,
                "software_version": None,
                "last_updated": None,
                "version_confidence": "low"
            }
    
    async def create_summary(self, content: str, metadata: Dict[str, Any]) -> str:
        """Stage 3: Create comprehensive summary."""
        config = self.get_ai_config_for_stage("summarization")
        
        prompt = f"""Create a comprehensive summary of this documentation:

Metadata: {json.dumps(metadata, indent=2)}
Content: {content[:4000]}...

Create a summary that includes:
1. Brief overview (1-2 sentences)
2. Key features or concepts covered
3. Who should read this documentation
4. What you can learn/accomplish
5. Prerequisites or dependencies mentioned

Make it informative and help users decide if this documentation is relevant to them:"""
        
        summary = await self.make_ai_request(
            config["provider"], config["model"], prompt,
            config["max_tokens"], config["temperature"]
        )
        
        return summary.strip() if summary else "Documentation summary unavailable."
    
    async def create_navigation_guide(self, pages: List[Dict[str, Any]], 
                                    crawl_metadata: Dict[str, Any]) -> str:
        """Stage 3b: Create navigation guide for the entire crawl."""
        config = self.get_ai_config_for_stage("guide_generation")
        
        pages_info = []
        for i, page in enumerate(pages):
            pages_info.append(f"Page {i+1}: {page.get('title', 'Untitled')}")
            if page.get('summary'):
                pages_info.append(f"  Summary: {page['summary'][:100]}...")
        
        pages_text = "\n".join(pages_info)
        
        prompt = f"""Create a navigation guide for this documentation collection:

Site: {crawl_metadata.get('domain', 'Unknown')}
Total Pages: {len(pages)}
Documentation Type: {crawl_metadata.get('doc_type', 'Unknown')}

Pages:
{pages_text}

Create a guide that includes:
1. Overview of what this documentation covers
2. Recommended reading order for beginners
3. Key sections to focus on for different use cases
4. Quick reference for specific topics

Format as markdown with clear sections:"""
        
        guide = await self.make_ai_request(
            config["provider"], config["model"], prompt,
            config["max_tokens"], config["temperature"]
        )
        
        return guide.strip() if guide else "Navigation guide unavailable."
    
    async def process_crawl(self, crawl_folder: Path) -> Dict[str, Any]:
        """Process a complete crawl with AI."""
        print(f"🤖 Processing crawl: {crawl_folder.name}")
        
        # Load existing metadata
        metadata_file = crawl_folder / "metadata.json"
        if not metadata_file.exists():
            print(f"❌ No metadata found for {crawl_folder.name}")
            return {}
        
        with open(metadata_file, 'r') as f:
            crawl_metadata = json.load(f)
        
        # Create AI processing folders
        cleaned_folder = crawl_folder / "cleaned"
        summaries_folder = crawl_folder / "summaries"
        cleaned_folder.mkdir(exist_ok=True)
        summaries_folder.mkdir(exist_ok=True)
        
        # Process each page
        pages_folder = crawl_folder / "pages"
        processed_pages = []
        
        if pages_folder.exists():
            page_files = sorted(list(pages_folder.glob("*.md")))
            
            for page_file in page_files:
                print(f"  📄 Processing {page_file.name}")
                
                # Read original content
                with open(page_file, 'r', encoding='utf-8') as f:
                    raw_content = f.read()
                
                # Stage 1: Clean content
                print("    🧹 Cleaning content...")
                cleaned_content = await self.clean_content(raw_content)
                
                # Save cleaned content
                cleaned_file = cleaned_folder / page_file.name
                with open(cleaned_file, 'w', encoding='utf-8') as f:
                    f.write(cleaned_content)
                
                # Stage 2: Extract metadata and version info
                print("    🔍 Extracting metadata...")
                content_metadata = await self.extract_metadata(cleaned_content, crawl_metadata['url'])
                version_info = await self.detect_version(cleaned_content, crawl_metadata['url'])
                
                # Stage 3: Create summary
                print("    📝 Creating summary...")
                summary = await self.create_summary(cleaned_content, content_metadata)
                
                # Save summary
                summary_file = summaries_folder / f"{page_file.stem}_summary.md"
                with open(summary_file, 'w', encoding='utf-8') as f:
                    f.write(f"# Summary: {content_metadata.get('product_name', 'Unknown')}\n\n")
                    f.write(f"**Source Page:** {page_file.name}\n")
                    f.write(f"**Type:** {content_metadata.get('doc_type', 'Unknown')}\n")
                    f.write(f"**Topics:** {', '.join(content_metadata.get('main_topics', []))}\n")
                    f.write(f"**Difficulty:** {content_metadata.get('difficulty_level', 'Unknown')}\n")
                    f.write(f"**Read Time:** ~{content_metadata.get('estimated_read_time', 0)} minutes\n\n")
                    if version_info.get('api_version'):
                        f.write(f"**API Version:** {version_info['api_version']}\n")
                    if version_info.get('software_version'):
                        f.write(f"**Software Version:** {version_info['software_version']}\n")
                    if version_info.get('last_updated'):
                        f.write(f"**Last Updated:** {version_info['last_updated']}\n")
                    f.write("\n---\n\n")
                    f.write(summary)
                
                processed_pages.append({
                    "file": page_file.name,
                    "title": content_metadata.get('product_name', 'Untitled'),
                    "metadata": content_metadata,
                    "version_info": version_info,
                    "summary": summary
                })
        
        # Stage 4: Create navigation guide
        if processed_pages:
            print("    🗺️  Creating navigation guide...")
            guide = await self.create_navigation_guide(processed_pages, crawl_metadata)
            
            guide_file = crawl_folder / "guide.md"
            with open(guide_file, 'w', encoding='utf-8') as f:
                f.write(guide)
        
        # Update crawl metadata with AI processing info
        crawl_metadata['ai_processed'] = True
        crawl_metadata['ai_processing_date'] = datetime.now().isoformat()
        crawl_metadata['processed_pages'] = len(processed_pages)
        
        # Extract overall metadata for library
        if processed_pages:
            # Combine all topics
            all_topics = []
            for page in processed_pages:
                all_topics.extend(page['metadata'].get('main_topics', []))
            
            # Get most common product name
            product_names = [p['metadata'].get('product_name', 'Unknown') for p in processed_pages]
            main_product = max(set(product_names), key=product_names.count) if product_names else 'Unknown'
            
            crawl_metadata['ai_analysis'] = {
                "main_product": main_product,
                "all_topics": list(set(all_topics)),
                "doc_types": list(set([p['metadata'].get('doc_type', 'Unknown') for p in processed_pages])),
                "version_info": processed_pages[0]['version_info'] if processed_pages else {}
            }
        
        # Save updated metadata
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(crawl_metadata, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Completed processing {crawl_folder.name}")
        return crawl_metadata
    
    async def update_library(self):
        """Stage 4: Update the master library.md file."""
        print("📚 Updating master library...")
        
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
        library_content = []
        library_content.append("# Documentation Library")
        library_content.append("")
        library_content.append("AI-processed documentation collection with intelligent analysis and organization.")
        library_content.append("")
        library_content.append(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        library_content.append(f"**Total Collections:** {len(processed_crawls)}")
        library_content.append("")
        
        # Group by product
        products = {}
        for crawl in processed_crawls:
            ai_analysis = crawl['metadata'].get('ai_analysis', {})
            product = ai_analysis.get('main_product', 'Unknown')
            
            if product not in products:
                products[product] = []
            products[product].append(crawl)
        
        # Generate sections for each product
        for product, crawls in products.items():
            library_content.append(f"## {product}")
            library_content.append("")
            
            for crawl in crawls:
                metadata = crawl['metadata']
                ai_analysis = metadata.get('ai_analysis', {})
                
                library_content.append(f"### {metadata.get('domain', 'Unknown Domain')}")
                library_content.append("")
                library_content.append(f"**📁 Folder:** `{crawl['folder']}`")
                library_content.append(f"**🌐 URL:** {metadata.get('url', 'Unknown')}")
                library_content.append(f"**📅 Crawled:** {metadata.get('crawl_date', 'Unknown')[:10]}")
                library_content.append(f"**📄 Pages:** {metadata.get('processed_pages', metadata.get('page_count', 0))}")
                
                if ai_analysis.get('version_info', {}).get('api_version'):
                    library_content.append(f"**🔖 API Version:** {ai_analysis['version_info']['api_version']}")
                
                if ai_analysis.get('all_topics'):
                    topics = ai_analysis['all_topics'][:5]  # Limit to first 5
                    library_content.append(f"**🏷️ Topics:** {', '.join(topics)}")
                
                if ai_analysis.get('doc_types'):
                    library_content.append(f"**📋 Types:** {', '.join(ai_analysis['doc_types'])}")
                
                library_content.append("")
                library_content.append(f"📖 **Browse:** `./browse-docs.py --details {crawl['folder']}`")
                library_content.append("")
                library_content.append("---")
                library_content.append("")
        
        # Write library file
        with open(self.library_file, 'w', encoding='utf-8') as f:
            f.write("\n".join(library_content))
        
        print(f"✅ Updated library with {len(processed_crawls)} collections")


def main():
    parser = argparse.ArgumentParser(description="Process documentation with AI")
    parser.add_argument("--crawl", help="Process specific crawl folder")
    parser.add_argument("--all", action="store_true", help="Process all unprocessed crawls")
    parser.add_argument("--update-library", action="store_true", help="Update master library")
    
    args = parser.parse_args()
    
    processor = AIProcessor()
    
    async def run_processing():
        if args.crawl:
            crawl_folder = processor.crawls_path / args.crawl
            if crawl_folder.exists():
                await processor.process_crawl(crawl_folder)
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
                            await processor.process_crawl(crawl_folder)
        
        if args.update_library or args.all:
            await processor.update_library()
    
    # Run async processing
    asyncio.run(run_processing())


if __name__ == "__main__":
    main()