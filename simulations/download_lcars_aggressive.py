#!/usr/bin/env python3
"""
Aggressive LCARS resource downloader.

Downloads ALL available LCARS resources from lcars.org.uk.
"""
import os
import re
import requests
import time
from pathlib import Path
from typing import List, Set, Dict, Optional
from urllib.parse import urljoin, urlparse
import concurrent.futures
from datetime import datetime
import json

# Configuration
LCARS_BASE_URL = "http://www.lcars.org.uk/"
OUTPUT_BASE = Path("../vault/Source material/external/lcars_complete")
OUTPUT_BASE.mkdir(parents=True, exist_ok=True)

# Known LCARS sections
LCARS_SECTIONS = [
    # Main sections
    "lcars_TNG_panels.htm",
    "lcars_TNG_Films_panels.htm", 
    "lcars_DS9_panels.htm",
    "lcars_VOY_panels.htm",  # Might 404 but try
    "lcars_ENT_panels.htm",  # Might 404 but try
    
    # Additional sections from site structure
    "lcars_st.htm",          # Starships
    "lcars_tm.htm",          # Technical manuals
    "lcars_mm.htm",          # Multimedia
    "lcars_sw.htm",          # Software
    "lcars_help.htm",        # Help
    "index.htm",             # Main index
]

# File extensions to download
DOWNLOAD_EXTENSIONS = {
    '.htm', '.html',
    '.jpg', '.jpeg', '.png', '.gif', '.bmp',
    '.swf', '.flv',            # Flash animations
    '.txt', '.pdf',            # Documentation
    '.mp3', '.wav',            # Sounds
    '.zip', '.rar',            # Archives
}

# Rate limiting
REQUEST_DELAY = 0.5  # seconds between requests
MAX_CONCURRENT = 5   # maximum concurrent downloads

class LCARSAggressiveDownloader:
    """Aggressive downloader for LCARS resources"""
    
    def __init__(self, base_url: str, output_dir: Path):
        self.base_url = base_url
        self.output_dir = output_dir
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; LCARS-Research/1.0; +research)',
        })
        
        # Track what we've processed
        self.processed_urls: Set[str] = set()
        self.discovered_urls: Set[str] = set()
        self.failed_urls: Set[str] = set()
        
        # Statistics
        self.stats = {
            'pages_downloaded': 0,
            'images_downloaded': 0,
            'other_files_downloaded': 0,
            'total_downloaded': 0,
            'total_failed': 0,
            'start_time': None,
            'end_time': None,
        }
    
    def normalize_url(self, url: str) -> str:
        """Normalize URL to absolute form"""
        if url.startswith('http://') or url.startswith('https://'):
            return url
        elif url.startswith('/'):
            return self.base_url.rstrip('/') + url
        else:
            # Relative URL
            return urljoin(self.base_url, url)
    
    def should_download(self, url: str) -> bool:
        """Check if we should download this URL"""
        # Skip if already processed
        if url in self.processed_urls:
            return False
        
        # Check if it's from lcars.org.uk
        parsed = urlparse(url)
        if 'lcars.org.uk' not in parsed.netloc and parsed.netloc != '':
            return False
        
        # Check file extension
        path = parsed.path.lower()
        ext = os.path.splitext(path)[1]
        
        if ext in DOWNLOAD_EXTENSIONS:
            return True
        
        # Also download if no extension but looks like a resource
        if not ext and 'lcars' in path:
            return True
        
        return False
    
    def extract_links(self, html_content: str, base_url: str) -> List[str]:
        """Extract all links from HTML content"""
        links = []
        
        # Regex patterns for different types of links
        patterns = [
            r'href=["\']([^"\']+)["\']',
            r'src=["\']([^"\']+)["\']',
            r'action=["\']([^"\']+)["\']',
            r'url\(["\']?([^"\'\)]+)["\']?\)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            for match in matches:
                # Clean up the URL
                url = match.split('#')[0].split('?')[0].strip()
                if url:
                    # Convert to absolute URL
                    absolute_url = urljoin(base_url, url)
                    links.append(absolute_url)
        
        return list(set(links))  # Remove duplicates
    
    def download_file(self, url: str, output_path: Path) -> bool:
        """Download a single file"""
        try:
            print(f"  Downloading: {url}")
            
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Check content type
            content_type = response.headers.get('content-type', '').lower()
            
            # Determine if it's binary
            is_binary = any(ct in content_type for ct in [
                'image/', 'application/', 'audio/', 'video/', 'octet-stream'
            ]) or not content_type.startswith('text/')
            
            if is_binary:
                with open(output_path, 'wb') as f:
                    f.write(response.content)
            else:
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(response.text)
            
            # Update statistics
            ext = os.path.splitext(output_path.name)[1].lower()
            if ext in {'.jpg', '.jpeg', '.png', '.gif', '.bmp'}:
                self.stats['images_downloaded'] += 1
            elif ext in {'.htm', '.html'}:
                self.stats['pages_downloaded'] += 1
            else:
                self.stats['other_files_downloaded'] += 1
            
            self.stats['total_downloaded'] += 1
            return True
            
        except Exception as e:
            print(f"    Failed: {e}")
            self.failed_urls.add(url)
            self.stats['total_failed'] += 1
            return False
    
    def process_url(self, url: str, depth: int = 0, max_depth: int = 3):
        """Process a URL and recursively follow links"""
        if depth > max_depth:
            return
        
        if url in self.processed_urls:
            return
        
        # Normalize URL
        normalized_url = self.normalize_url(url)
        
        if not self.should_download(normalized_url):
            return
        
        print(f"\nDepth {depth}: Processing {normalized_url}")
        
        # Determine output path
        parsed = urlparse(normalized_url)
        rel_path = parsed.path.lstrip('/')
        
        if not rel_path:
            rel_path = 'index.html'
        
        # Clean up path
        rel_path = rel_path.replace('..', '').replace('//', '/')
        output_path = self.output_dir / rel_path
        
        # Create directory if needed
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Download the file
        success = self.download_file(normalized_url, output_path)
        
        if success:
            self.processed_urls.add(normalized_url)
            
            # If it's HTML, extract and queue more links
            if output_path.suffix.lower() in {'.htm', '.html'}:
                try:
                    with open(output_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Extract links
                    new_links = self.extract_links(content, normalized_url)
                    
                    # Add to discovered URLs
                    for link in new_links:
                        if link not in self.discovered_urls:
                            self.discovered_urls.add(link)
                            
                            # Process recursively
                            if depth < max_depth:
                                # Small delay for rate limiting
                                time.sleep(REQUEST_DELAY)
                                self.process_url(link, depth + 1, max_depth)
                    
                except Exception as e:
                    print(f"    Error parsing HTML: {e}")
        
        # Rate limiting
        time.sleep(REQUEST_DELAY)
    
    def crawl_section(self, section_path: str):
        """Crawl a specific LCARS section"""
        section_url = urljoin(self.base_url, section_path)
        print(f"\n{'='*60}")
        print(f"Crawling section: {section_path}")
        print(f"URL: {section_url}")
        print(f"{'='*60}")
        
        self.process_url(section_url, max_depth=5)
    
    def run(self):
        """Run the complete download process"""
        self.stats['start_time'] = datetime.now().isoformat()
        
        print("LCARS Aggressive Downloader")
        print("=" * 60)
        print(f"Base URL: {self.base_url}")
        print(f"Output directory: {self.output_dir}")
        print(f"Maximum concurrent: {MAX_CONCURRENT}")
        print(f"Request delay: {REQUEST_DELAY}s")
        print("=" * 60)
        
        # Use ThreadPoolExecutor for concurrent downloads
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_CONCURRENT) as executor:
            # Submit all sections for crawling
            futures = []
            for section in LCARS_SECTIONS:
                future = executor.submit(self.crawl_section, section)
                futures.append(future)
            
            # Wait for all to complete
            concurrent.futures.wait(futures)
        
        # Try to discover more sections from downloaded pages
        print(f"\n{'='*60}")
        print("Discovering additional sections...")
        print(f"{'='*60}")
        
        # Look for additional LCARS pages
        html_files = list(self.output_dir.rglob("*.htm")) + list(self.output_dir.rglob("*.html"))
        
        for html_file in html_files[:20]:  # Limit to first 20 to avoid infinite recursion
            try:
                with open(html_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Look for LCARS page links
                lcars_links = re.findall(r'href=["\'](lcars_[^"\']+)["\']', content, re.IGNORECASE)
                
                for link in lcars_links:
                    if link not in LCARS_SECTIONS:
                        print(f"  Found new section: {link}")
                        self.crawl_section(link)
                        
            except Exception as e:
                print(f"  Error reading {html_file}: {e}")
        
        # Final statistics
        self.stats['end_time'] = datetime.now().isoformat()
        
        print(f"\n{'='*60}")
        print("DOWNLOAD COMPLETE")
        print(f"{'='*60}")
        
        # Calculate duration
        start = datetime.fromisoformat(self.stats['start_time'])
        end = datetime.fromisoformat(self.stats['end_time'])
        duration = end - start
        
        print(f"\nStatistics:")
        print(f"  Pages downloaded: {self.stats['pages_downloaded']}")
        print(f"  Images downloaded: {self.stats['images_downloaded']}")
        print(f"  Other files downloaded: {self.stats['other_files_downloaded']}")
        print(f"  Total downloaded: {self.stats['total_downloaded']}")
        print(f"  Total failed: {self.stats['total_failed']}")
        print(f"  Unique URLs processed: {len(self.processed_urls)}")
        print(f"  Unique URLs discovered: {len(self.discovered_urls)}")
        print(f"  Duration: {duration}")
        
        # Save statistics
        stats_file = self.output_dir / "download_statistics.json"
        with open(stats_file, 'w') as f:
            json.dump(self.stats, f, indent=2)
        
        # Save URL lists
        urls_file = self.output_dir / "processed_urls.txt"
        with open(urls_file, 'w') as f:
            for url in sorted(self.processed_urls):
                f.write(f"{url}\n")
        
        failed_file = self.output_dir / "failed_urls.txt"
        with open(failed_file, 'w') as f:
            for url in sorted(self.failed_urls):
                f.write(f"{url}\n")
        
        print(f"\nFiles saved:")
        print(f"  Statistics: {stats_file}")
        print(f"  Processed URLs: {urls_file}")
        print(f"  Failed URLs: {failed_file}")
        
        # Generate inventory of downloaded files
        self.generate_inventory()
    
    def generate_inventory(self):
        """Generate inventory of downloaded files"""
        inventory = {
            'html_pages': [],
            'images': [],
            'flash_files': [],
            'other_files': [],
            'by_extension': {},
        }
        
        for file_path in self.output_dir.rglob("*"):
            if file_path.is_file():
                rel_path = str(file_path.relative_to(self.output_dir))
                ext = file_path.suffix.lower()
                
                # Categorize
                if ext in {'.htm', '.html'}:
                    inventory['html_pages'].append(rel_path)
                elif ext in {'.jpg', '.jpeg', '.png', '.gif', '.bmp'}:
                    inventory['images'].append(rel_path)
                elif ext in {'.swf', '.flv'}:
                    inventory['flash_files'].append(rel_path)
                else:
                    inventory['other_files'].append(rel_path)
                
                # Count by extension
                inventory['by_extension'][ext] = inventory['by_extension'].get(ext, 0) + 1
        
        # Save inventory
        inventory_file = self.output_dir / "file_inventory.json"
        with open(inventory_file, 'w') as f:
            json.dump(inventory, f, indent=2)
        
        print(f"  File inventory: {inventory_file}")
        
        # Print summary
        print(f"\nFile inventory summary:")
        print(f"  HTML pages: {len(inventory['html_pages'])}")
        print(f"  Images: {len(inventory['images'])}")
        print(f"  Flash files: {len(inventory['flash_files'])}")
        print(f"  Other files: {len(inventory['other_files'])}")
        print(f"  Total files: {sum(inventory['by_extension'].values())}")
        
        print(f"\nExtensions found:")
        for ext, count in sorted(inventory['by_extension'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {ext if ext else '(no extension)'}: {count}")


def main():
    """Main function"""
    print("LCARS Aggressive Resource Downloader")
    print("=" * 60)
    print("This will download ALL available LCARS resources from lcars.org.uk")
    print("WARNING: This may take a while and download significant data.")
    print("=" * 60)
    
    # Create output directory with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = OUTPUT_BASE / f"download_{timestamp}"
    
    # Confirm
    response = input(f"\nProceed with download to {output_dir}? (y/n): ").strip().lower()
    
    if response != 'y':
        print("Download cancelled.")
        return
    
    # Create downloader and run
    downloader = LCARSAggressiveDownloader(LCARS_BASE_URL, output_dir)
    
    try:
        downloader.run()
        print(f"\n✅ Download complete!")
        print(f"\nNext steps:")
        print(f"1. Run analyze_lcars_screens.py on the downloaded data")
        print(f"2. Extract patterns from the complete LCARS collection")
        print(f"3. Validate against our LCARS Pattern Library")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Download interrupted by user.")
        print("Partial results saved.")
    except Exception as e:
        print(f"\n❌ Download failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()