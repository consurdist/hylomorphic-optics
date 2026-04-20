#!/usr/bin/env python3
"""
Consolidated LCARS data collection tool.
Combines functionality from:
- download_lcars_aggressive.py (comprehensive downloading)
- download_lcars_resources.py (resource gathering)
- download_youtube_lcars.py (video downloading)

Features:
- Comprehensive LCARS resource discovery and downloading
- YouTube video downloading for LCARS content
- Resource organization and cataloging
- Batch processing with progress tracking
"""
import os
import re
import sys
import json
import time
import requests
from pathlib import Path
from typing import List, Set, Dict, Optional, Any
from urllib.parse import urljoin, urlparse
from datetime import datetime
import concurrent.futures
import subprocess
import yt_dlp

class LcarsDataCollector:
    """Consolidated LCARS data collection tool"""
    
    def __init__(self, output_base: Path = None):
        self.output_base = output_base or Path("../vault/Source material/external/lcars_data")
        self.output_base.mkdir(parents=True, exist_ok=True)
        
        # LCARS source configuration
        self.lcars_sources = {
            'lcars_org_uk': {
                'base_url': 'http://www.lcars.org.uk/',
                'sections': [
                    'lcars_TNG_panels.htm',
                    'lcars_TNG_Films_panels.htm',
                    'lcars_DS9_panels.htm',
                    'lcars_VOY_panels.htm',
                    'lcars_ENT_panels.htm'
                ]
            }
        }
        
        # YouTube search terms for LCARS content
        self.youtube_queries = [
            'LCARS interface',
            'Star Trek LCARS',
            'TNG LCARS',
            'DS9 LCARS',
            'Voyager LCARS',
            'Enterprise LCARS',
            'LCARS animation',
            'LCARS screensaver'
        ]
        
        # Request headers to mimic browser
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def download_from_lcars_org(self, max_pages: int = 50) -> Dict:
        """
        Download resources from lcars.org.uk
        
        Returns:
            Dictionary with download statistics and file list
        """
        print("=" * 80)
        print("LCARS.ORG.UK RESOURCE DOWNLOAD")
        print(f"Output directory: {self.output_base}")
        print("=" * 80)
        
        stats = {
            'total_images': 0,
            'successful_downloads': 0,
            'failed_downloads': 0,
            'sections_processed': 0,
            'downloaded_files': [],
            'start_time': datetime.now().isoformat()
        }
        
        source = self.lcars_sources['lcars_org_uk']
        base_url = source['base_url']
        
        # Create directory for this source
        source_dir = self.output_base / 'lcars_org_uk'
        source_dir.mkdir(parents=True, exist_ok=True)
        
        # Process each section
        for section in source['sections'][:max_pages]:
            section_url = urljoin(base_url, section)
            print(f"\n📄 Processing section: {section}")
            
            try:
                # Download the HTML page
                response = requests.get(section_url, headers=self.headers, timeout=30)
                response.raise_for_status()
                
                # Parse HTML for image links
                image_urls = self.extract_image_urls(response.text, base_url)
                print(f"  Found {len(image_urls)} potential images")
                
                if not image_urls:
                    continue
                
                # Download images
                section_stats = self.download_images(image_urls, source_dir / section.replace('.htm', ''))
                
                # Update overall stats
                stats['total_images'] += section_stats['total']
                stats['successful_downloads'] += section_stats['successful']
                stats['failed_downloads'] += section_stats['failed']
                stats['downloaded_files'].extend(section_stats['downloaded_files'])
                stats['sections_processed'] += 1
                
                # Be respectful - add delay between sections
                time.sleep(2)
                
            except requests.exceptions.RequestException as e:
                print(f"  ❌ Failed to process {section_url}: {e}")
                continue
        
        stats['end_time'] = datetime.now().isoformat()
        stats['elapsed_seconds'] = (datetime.fromisoformat(stats['end_time']) - 
                                  datetime.fromisoformat(stats['start_time'])).total_seconds()
        
        print("\n" + "=" * 80)
        print("DOWNLOAD SUMMARY")
        print(f"  Sections processed: {stats['sections_processed']}")
        print(f"  Total images found: {stats['total_images']}")
        print(f"  Successfully downloaded: {stats['successful_downloads']}")
        print(f"  Failed downloads: {stats['failed_downloads']}")
        print(f"  Elapsed time: {stats['elapsed_seconds']:.1f}s")
        print("=" * 80)
        
        # Save download report
        self.save_download_report(stats, source_dir)
        
        return stats
    
    def extract_image_urls(self, html_content: str, base_url: str) -> Set[str]:
        """Extract image URLs from HTML content"""
        image_urls = set()
        
        # Regular expressions for finding image URLs
        patterns = [
            # Simple img tags
            r'<img[^>]+src="([^"]+)"',
            # Background images
            r'background="([^"]+)"',
            r'background-image:\s*url\(["\']?([^"\'\)]+)["\']?\)',
            # Linked images
            r'<a[^>]+href="([^"]+\.(?:jpg|jpeg|png|gif|bmp))"',
            # LCARS-specific patterns
            r'LCARS[^"]+\.(?:jpg|jpeg|png|gif)',
            r'lcars[^"]+\.(?:jpg|jpeg|png|gif)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            for match in matches:
                # Handle both relative and absolute URLs
                if match.startswith('http'):
                    image_urls.add(match)
                else:
                    # Construct absolute URL
                    absolute_url = urljoin(base_url, match)
                    image_urls.add(absolute_url)
        
        # Filter to common image extensions
        filtered_urls = set()
        image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
        
        for url in image_urls:
            parsed = urlparse(url)
            path = parsed.path.lower()
            if any(path.endswith(ext) for ext in image_extensions):
                filtered_urls.add(url)
        
        return filtered_urls
    
    def download_images(self, image_urls: Set[str], output_dir: Path) -> Dict:
        """Download images from URLs"""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        stats = {
            'total': len(image_urls),
            'successful': 0,
            'failed': 0,
            'downloaded_files': []
        }
        
        print(f"  Downloading to: {output_dir}")
        
        # Use ThreadPoolExecutor for parallel downloads
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            future_to_url = {
                executor.submit(self.download_single_image, url, output_dir): url
                for url in image_urls
            }
            
            for i, future in enumerate(concurrent.futures.as_completed(future_to_url), 1):
                url = future_to_url[future]
                try:
                    result = future.result(timeout=30)
                    if result:
                        stats['successful'] += 1
                        stats['downloaded_files'].append(result)
                        print(f"\r    Downloaded {i}/{len(image_urls)}: {Path(result).name}", end="")
                    else:
                        stats['failed'] += 1
                except Exception as e:
                    stats['failed'] += 1
                    print(f"\r    Failed {url}: {e}", end="")
        
        print()  # New line after progress
        
        return stats
    
    def download_single_image(self, url: str, output_dir: Path) -> Optional[str]:
        """Download a single image"""
        try:
            # Generate filename from URL
            parsed = urlparse(url)
            filename = os.path.basename(parsed.path)
            if not filename:
                # Generate a filename if none in URL
                filename = f"image_{hash(url) % 1000000}.jpg"
            
            output_path = output_dir / filename
            
            # Skip if already exists
            if output_path.exists():
                # Check if file is valid (non-zero size)
                if output_path.stat().st_size > 0:
                    return str(output_path)
            
            # Download the image
            response = requests.get(url, headers=self.headers, timeout=30, stream=True)
            response.raise_for_status()
            
            # Save the image
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # Verify the download
            if output_path.stat().st_size > 0:
                return str(output_path)
            else:
                output_path.unlink()  # Delete empty file
                return None
                
        except Exception as e:
            return None
    
    def download_youtube_lcars(self, max_videos: int = 10) -> Dict:
        """
        Download LCARS-related videos from YouTube
        
        Returns:
            Dictionary with download statistics
        """
        print("=" * 80)
        print("YOUTUBE LCARS VIDEO DOWNLOAD")
        print(f"Output directory: {self.output_base}")
        print("=" * 80)
        
        # Create video directory
        video_dir = self.output_base / 'youtube_videos'
        video_dir.mkdir(parents=True, exist_ok=True)
        
        stats = {
            'total_queries': len(self.youtube_queries),
            'videos_found': 0,
            'videos_downloaded': 0,
            'download_failed': 0,
            'downloaded_files': [],
            'start_time': datetime.now().isoformat()
        }
        
        # Configure yt-dlp options
        ydl_opts = {
            'format': 'best[height<=720]',  # Max 720p to save space
            'outtmpl': str(video_dir / '%(title)s.%(ext)s'),
            'quiet': False,
            'no_warnings': False,
            'ignoreerrors': True,
            'nooverwrites': True,
            'sleep_interval': 2,
            'max_sleep_interval': 5,
            'retries': 3,
            'fragment_retries': 3,
            'skip_unavailable_fragments': True,
            'extract_flat': False,
            'noplaylist': True,
            'progress_hooks': [self.yt_dlp_progress_hook]
        }
        
        try:
            # Try each search query
            for query in self.youtube_queries:
                print(f"\n🔍 Searching YouTube for: {query}")
                
                yt_search_url = f"ytsearch{max_videos}:{query}"
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    try:
                        # Get video info without downloading first
                        info = ydl.extract_info(yt_search_url, download=False)
                        
                        if not info or 'entries' not in info:
                            print("  No videos found for this query")
                            continue
                        
                        videos = info['entries']
                        print(f"  Found {len(videos)} videos")
                        
                        # Download each video
                        for video in videos:
                            if stats['videos_downloaded'] >= max_videos:
                                print("  Reached maximum video limit")
                                break
                            
                            try:
                                video_url = video.get('webpage_url')
                                if not video_url:
                                    continue
                                
                                print(f"  Downloading: {video.get('title', 'Unknown')}")
                                
                                # Actually download the video
                                ydl.download([video_url])
                                
                                # Check if file was downloaded
                                # yt-dlp's output template determines the filename
                                # We'll assume it succeeded if no exception was raised
                                stats['videos_downloaded'] += 1
                                stats['downloaded_files'].append({
                                    'title': video.get('title'),
                                    'url': video_url,
                                    'query': query
                                })
                                
                                # Respectful delay
                                time.sleep(1)
                                
                            except Exception as e:
                                print(f"  ❌ Failed to download video: {e}")
                                stats['download_failed'] += 1
                        
                    except Exception as e:
                        print(f"  ❌ Search query failed: {e}")
                        continue
                
                if stats['videos_downloaded'] >= max_videos:
                    break
        
        except Exception as e:
            print(f"❌ YouTube download process failed: {e}")
        
        stats['end_time'] = datetime.now().isoformat()
        
        print("\n" + "=" * 80)
        print("YOUTUBE DOWNLOAD SUMMARY")
        print(f"  Videos downloaded: {stats['videos_downloaded']}")
        print(f"  Download failures: {stats['download_failed']}")
        print("=" * 80)
        
        # Save YouTube download report
        self.save_youtube_report(stats, video_dir)
        
        return stats
    
    def yt_dlp_progress_hook(self, d):
        """Progress hook for yt-dlp"""
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', '0%').strip()
            speed = d.get('_speed_str', '').strip()
            eta = d.get('_eta_str', '').strip()
            
            print(f"\r    Downloading... {percent} at {speed} ETA: {eta}", end="")
        elif d['status'] == 'finished':
            print(f"\r    Download complete!", end="")
    
    def save_download_report(self, stats: Dict, output_dir: Path):
        """Save download statistics and file list"""
        report_path = output_dir / 'download_report.json'
        
        report = {
            'metadata': {
                'generated': datetime.now().isoformat(),
                'source': 'lcars.org.uk',
                'method': 'web_scraping'
            },
            'statistics': stats,
            'files': stats['downloaded_files']
        }
        
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n📊 Download report saved to: {report_path}")
    
    def save_youtube_report(self, stats: Dict, output_dir: Path):
        """Save YouTube download statistics"""
        report_path = output_dir / 'youtube_report.json'
        
        report = {
            'metadata': {
                'generated': datetime.now().isoformat(),
                'source': 'YouTube',
                'method': 'yt-dlp'
            },
            'statistics': stats,
            'download_queries': self.youtube_queries
        }
        
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n📊 YouTube report saved to: {report_path}")
    
    def run_comprehensive_collection(self):
        """Run complete LCARS data collection"""
        print("🚀 LCARS COMPREHENSIVE DATA COLLECTION")
        print("This will gather LCARS resources from multiple sources")
        print("=" * 80)
        
        all_stats = {
            'web_resources': {},
            'youtube_videos': {},
            'start_time': datetime.now().isoformat()
        }
        
        # 1. Download from lcars.org.uk
        print("\n1️⃣  Downloading from lcars.org.uk")
        web_stats = self.download_from_lcars_org()
        all_stats['web_resources'] = web_stats
        
        # 2. Download YouTube videos (optional)
        print("\n2️⃣  Downloading YouTube LCARS videos")
        youtube_stats = self.download_youtube_lcars(max_videos=5)
        all_stats['youtube_videos'] = youtube_stats
        
        # Generate final report
        all_stats['end_time'] = datetime.now().isoformat()
        
        final_report_path = self.output_base / 'comprehensive_collection_report.json'
        with open(final_report_path, 'w') as f:
            json.dump(all_stats, f, indent=2)
        
        print("\n" + "=" * 80)
        print("✅ COMPREHENSIVE COLLECTION COMPLETE")
        print(f"   Web resources: {web_stats['successful_downloads']} files")
        print(f"   YouTube videos: {youtube_stats['videos_downloaded']} videos")
        print(f"   Total elapsed: {all_stats['end_time']}")
        print(f"   Report saved to: {final_report_path}")
        print("=" * 80)

def main():
    """Main execution function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Consolidated LCARS data collection tool")
    parser.add_argument("--output-dir", help="Output directory for collected data")
    parser.add_argument("--mode", choices=['web', 'youtube', 'all'], default='all',
                       help="Collection mode: web (lcars.org.uk), youtube, or all")
    parser.add_argument("--max-web-pages", type=int, default=50,
                       help="Maximum web pages to process (web mode)")
    parser.add_argument("--max-videos", type=int, default=10,
                       help="Maximum videos to download (youtube mode)")
    
    args = parser.parse_args()
    
    collector = LcarsDataCollector(
        output_base=Path(args.output_dir) if args.output_dir else None
    )
    
    if args.mode == 'web':
        collector.download_from_lcars_org(max_pages=args.max_web_pages)
    elif args.mode == 'youtube':
        collector.download_youtube_lcars(max_videos=args.max_videos)
    else:  # all
        collector.run_comprehensive_collection()

if __name__ == "__main__":
    main()