#!/usr/bin/env python3
"""
Download LCARS resources for analysis.

Targets:
1. LCARS.org.uk animated screens
2. YouTube LCARS compilation videos
3. Reference screenshots and documentation
"""
import os
import sys
import requests
from pathlib import Path
from typing import List, Optional
import time

# Configuration
LCARS_BASE_URL = "http://www.lcars.org.uk/"
OUTPUT_DIR = Path("../vault/Source material/external/lcars_resources")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Key LCARS pages to download
LCARS_PAGES = [
    "lcars_TNG_panels.htm",          # Main TNG panels
    "lcars_TNG_Films_panels.htm",    # Film panels
    "lcars_DS9_panels.htm",          # Deep Space Nine
    "lcars_VOY_panels.htm",          # Voyager
    "lcars_ENT_panels.htm",          # Enterprise
]

# Known animation files (from inspecting the pages)
ANIMATION_PATTERNS = [
    "lcars_zj.htm", "lcars_k.htm", "lcars_zk.htm",
    "lcars_l.htm", "lcars_zb.htm", "lcars_e.htm",
    "lcars_zq.htm", "lcars_zg.htm", "lcars_z.htm",
    "lcars_zh.htm", "lcars_u.htm", "lcars_aam.htm",
    # Add more as identified
]

def download_page(url: str, output_path: Path) -> bool:
    """Download a single webpage"""
    try:
        print(f"Downloading: {url}")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        print(f"  Saved to: {output_path}")
        return True
        
    except Exception as e:
        print(f"  Error downloading {url}: {e}")
        return False

def extract_animation_links(html_content: str) -> List[str]:
    """Extract animation file links from HTML"""
    # Simple extraction - looking for common patterns
    import re
    
    # Look for .htm files that are likely animations
    patterns = [
        r'href="([^"]+\.htm)"',
        r'src="([^"]+\.(?:swf|gif|png|jpg))"',
    ]
    
    links = []
    for pattern in patterns:
        matches = re.findall(pattern, html_content, re.IGNORECASE)
        links.extend(matches)
    
    # Filter to likely LCARS animations
    lcars_links = [link for link in links if 'lcars' in link.lower()]
    
    return list(set(lcars_links))  # Remove duplicates

def download_lcars_pages():
    """Download main LCARS pages and extract animations"""
    print("Downloading LCARS resources from lcars.org.uk")
    print("=" * 60)
    
    pages_dir = OUTPUT_DIR / "pages"
    pages_dir.mkdir(exist_ok=True)
    
    downloaded_pages = 0
    animation_links_found = []
    
    for page in LCARS_PAGES:
        url = LCARS_BASE_URL + page
        output_path = pages_dir / page
        
        if download_page(url, output_path):
            downloaded_pages += 1
            
            # Extract animation links from downloaded page
            try:
                with open(output_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                animations = extract_animation_links(content)
                animation_links_found.extend(animations)
                print(f"  Found {len(animations)} animation links")
                
            except Exception as e:
                print(f"  Error parsing page: {e}")
        
        time.sleep(1)  # Be respectful to the server
    
    # Download discovered animations
    if animation_links_found:
        print(f"\nFound {len(animation_links_found)} total animation links")
        animations_dir = OUTPUT_DIR / "animations"
        animations_dir.mkdir(exist_ok=True)
        
        downloaded_animations = 0
        
        # Create animations directory
        animations_dir = OUTPUT_DIR / "animations"
        animations_dir.mkdir(exist_ok=True)
        
        # Download animations (limited to prevent overload)
        for i, link in enumerate(set(animation_links_found[:20])):  # Limit to 20
            try:
                # Handle relative URLs
                if link.startswith('/'):
                    animation_url = "http://www.lcars.org.uk" + link
                elif '://' not in link:
                    animation_url = LCARS_BASE_URL + link
                else:
                    animation_url = link
                
                # Determine file type
                filename = os.path.basename(link)
                output_path = animations_dir / filename
                
                # Skip if already exists
                if output_path.exists():
                    print(f"  Skipping (exists): {filename}")
                    continue
                
                print(f"  Downloading animation {i+1}/{len(animation_links_found[:20])}: {filename}")
                
                response = requests.get(animation_url, timeout=30)
                response.raise_for_status()
                
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                
                downloaded_animations += 1
                time.sleep(0.5)  # Small delay between downloads
                
            except Exception as e:
                print(f"    Error downloading animation: {e}")
    
    print(f"\nDownload Summary:")
    print(f"  Pages downloaded: {downloaded_pages}/{len(LCARS_PAGES)}")
    print(f"  Animation links found: {len(set(animation_links_found))}")
    print(f"  Animations downloaded: {downloaded_animations}")
    print(f"\nFiles saved in: {OUTPUT_DIR}")

def create_youtube_analysis_plan():
    """Create plan for YouTube video analysis"""
    print("\nYouTube Analysis Plan")
    print("=" * 60)
    
    # Key YouTube search terms for LCARS
    search_terms = [
        "Star Trek TNG LCARS interface",
        "LCARS animation compilation",
        "TNG bridge console operation",
        "LCARS red alert sequence",
        "Star Trek computer interface",
        "TNG LCARS screen",
        "Star Trek The Next Generation computer",
        "LCARS Okudagram",
    ]
    
    print("Recommended YouTube searches:")
    for term in search_terms:
        print(f"  • {term}")
    
    print("\nAnalysis goals:")
    print("  1. Timing measurements for animations")
    print("  2. Color value extraction from screens")
    print("  3. Motion pattern analysis")
    print("  4. Emergency protocol documentation")
    print("  5. Frame-by-frame analysis of transitions")
    
    print("\nTools needed:")
    print("  • pytubefix (updated fork of pytube) for video downloading")
    print("  • OpenCV for frame analysis")
    print("  • Image processing for color extraction")
    print("  • Cookies file for authentication")
    
    print("\nCookies location:")
    cookies_path = "/home/stephen/.openclaw/workspace-uui/www.youtube.com_cookies.txt"
    print(f"  {cookies_path}")

def main():
    """Main function"""
    print("LCARS Resource Collection and Analysis Setup")
    print("=" * 60)
    
    # Check if we can download
    try:
        import requests
        print("✅ requests module available")
    except ImportError:
        print("❌ requests module not installed")
        print("  Install with: pip install requests")
        return
    
    # Create directory structure
    (OUTPUT_DIR / "external").mkdir(exist_ok=True)
    (OUTPUT_DIR / "analysis").mkdir(exist_ok=True)
    
    # Option 1: Download LCARS pages
    print("\n1. Download LCARS resources from lcars.org.uk")
    response = input("   Download now? (y/n): ").strip().lower()
    
    if response == 'y':
        download_lcars_pages()
    else:
        print("   Skipping download.")
    
    # Option 2: YouTube analysis setup
    print("\n2. YouTube analysis setup")
    print("   For analyzing TNG clips, we need:")
    print("   - pytubefix: pip install pytubefix")
    print("   - video analysis tools: pip install opencv-python moviepy")
    print("   - Cookies file available at:")
    print("     /home/stephen/.openclaw/workspace-uui/www.youtube.com_cookies.txt")
    
    response = input("   Install YouTube/video analysis tools? (y/n): ").strip().lower()
    
    if response == 'y':
        print("   Run: pip install pytubefix opencv-python moviepy")
        print("   Then we can download and analyze specific TNG clips")
        print("   Using cookies file for authentication")
    
    # Option 3: Run new Python scripts
    print("\n3. Run new LCARS analysis scripts")
    print("   Available scripts:")
    print("   - lcars_patterns.py: LCARS pattern implementation")
    print("   - lcars_optical_integration.py: Optical simulation integration")
    print("   - test_lcars.py: Simple test script")
    
    response = input("   Run test_lcars.py to verify installation? (y/n): ").strip().lower()
    
    if response == 'y':
        print("\nRunning test_lcars.py...")
        try:
            import subprocess
            result = subprocess.run(['python', 'test_lcars.py'], 
                                  capture_output=True, text=True)
            print(result.stdout)
            if result.stderr:
                print("Errors:", result.stderr)
        except Exception as e:
            print(f"Error running script: {e}")
    
    print("\n" + "=" * 60)
    print("Setup complete!")
    print("\nNext steps:")
    print("1. Download specific TNG episodes/clips for frame analysis")
    print("2. Analyze LCARS animations for timing and transition patterns")
    print("3. Validate extracted patterns against video evidence")
    print("4. Refine algorithms based on empirical data")


if __name__ == "__main__":
    import os
    from pathlib import Path
    
    # Set up paths
    OUTPUT_DIR = Path(__file__).parent.parent / "vault" / "Source material" / "external" / "lcars_analysis"
    
    download_lcars_pages()