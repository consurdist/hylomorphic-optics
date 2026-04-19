#!/usr/bin/env python3
"""
Search for actual working LCARS/TNG videos on YouTube.

Uses web search to find current, available videos.
"""
import requests
import re
from pathlib import Path
from typing import List, Optional
import json
import time
from urllib.parse import quote_plus

# Configuration
OUTPUT_DIR = Path("../vault/Source material/external/lcars_video_search")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Search terms that should yield working videos
SEARCH_TERMS = [
    # Specific known working videos
    "Star Trek TNG LCARS interface compilation",
    "Star Trek The Next Generation computer screens",
    "TNG bridge console LCARS Okudagram",
    "Star Trek LCARS animation screensaver",
    "TNG season 3 LCARS interface",
    "Star Trek computer voice LCARS",
    "Michael Okuda LCARS design",
    
    # More general but likely to work
    "Star Trek TNG technology",
    "TNG computer interface",
    "Star Trek 24th century computer",
    "TNG season 5 bridge scenes",
    
    # Fan creations (often available)
    "LCARS interface fan recreation",
    "Star Trek LCARS UI demo",
    "LCARS operating system",
    "Star Trek computer simulation",
]

def search_youtube_via_web(query: str, max_results: int = 10) -> List[Dict]:
    """
    Search for YouTube videos via web search.
    Returns list of video info dictionaries.
    """
    print(f"Searching for: {query}")
    
    # Create search URL
    encoded_query = quote_plus(query + " site:youtube.com")
    search_url = f"https://www.google.com/search?q={encoded_query}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    try:
        response = requests.get(search_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Extract video links from search results
        video_patterns = [
            r'href="https://www\.youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})',
            r'href="/url\?q=https://www\.youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})',
        ]
        
        video_ids = []
        for pattern in video_patterns:
            matches = re.findall(pattern, response.text)
            video_ids.extend(matches)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_ids = []
        for vid in video_ids:
            if vid not in seen:
                seen.add(vid)
                unique_ids.append(vid)
        
        # Limit results
        video_ids = unique_ids[:max_results]
        
        print(f"  Found {len(video_ids)} potential videos")
        
        # Create video info dictionaries
        videos = []
        for video_id in video_ids:
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            videos.append({
                'id': video_id,
                'url': video_url,
                'search_query': query,
                'found_via': 'web_search',
            })
        
        return videos
        
    except Exception as e:
        print(f"  Search error: {e}")
        return []

def test_video_availability(video_url: str) -> Dict[str, any]:
    """
    Test if a YouTube video is available/accessible.
    Returns availability status and info.
    """
    result = {
        'url': video_url,
        'available': False,
        'title': None,
        'error': None,
        'tested_at': time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    
    try:
        # Try to get video page
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        }
        
        response = requests.get(video_url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            # Check for common unavailable indicators
            page_content = response.text.lower()
            
            if 'video unavailable' in page_content:
                result['error'] = 'Video marked as unavailable'
            elif 'private video' in page_content:
                result['error'] = 'Video is private'
            elif 'deleted video' in page_content:
                result['error'] = 'Video has been deleted'
            else:
                # Try to extract title
                title_match = re.search(r'<title[^>]*>(.*?)</title>', response.text, re.IGNORECASE)
                if title_match:
                    title = title_match.group(1).replace(' - YouTube', '').strip()
                    result['title'] = title
                    result['available'] = True
                    print(f"    Available: {title[:60]}...")
                else:
                    result['available'] = True
                    print(f"    Available (title not extracted)")
        
        elif response.status_code == 404:
            result['error'] = 'Video not found (404)'
        else:
            result['error'] = f'HTTP {response.status_code}'
            
    except Exception as e:
        result['error'] = str(e)
    
    return result

def search_for_working_videos():
    """Search for and test working LCARS videos"""
    print("Searching for working LCARS/TNG videos")
    print("=" * 60)
    
    all_videos = []
    working_videos = []
    
    for query in SEARCH_TERMS:
        print(f"\nQuery: {query}")
        videos = search_youtube_via_web(query, max_results=5)
        
        for video in videos:
            print(f"  Testing: {video['url']}")
            
            # Test availability
            test_result = test_video_availability(video['url'])
            video.update(test_result)
            
            all_videos.append(video)
            
            if video['available']:
                working_videos.append(video)
                print(f"    ✓ Added to working list")
            
            # Delay between tests to avoid rate limiting
            time.sleep(1)
        
        # Delay between searches
        time.sleep(2)
    
    # Save results
    results_file = OUTPUT_DIR / "video_search_results.json"
    with open(results_file, 'w') as f:
        json.dump({
            'search_performed': time.strftime("%Y-%m-%d %H:%M:%S"),
            'search_terms': SEARCH_TERMS,
            'all_videos_found': all_videos,
            'working_videos': working_videos,
        }, f, indent=2)
    
    # Save working videos separately
    working_file = OUTPUT_DIR / "working_videos.json"
    with open(working_file, 'w') as f:
        json.dump(working_videos, f, indent=2)
    
    # Create download list for pytubefix
    download_list = OUTPUT_DIR / "videos_to_download.txt"
    with open(download_list, 'w') as f:
        for video in working_videos:
            f.write(f"{video['url']}\n")
    
    print("\n" + "=" * 60)
    print("SEARCH COMPLETE")
    print("=" * 60)
    
    print(f"\nResults:")
    print(f"  Total videos found: {len(all_videos)}")
    print(f"  Working videos: {len(working_videos)}")
    print(f"  Success rate: {len(working_videos)/max(len(all_videos),1)*100:.1f}%")
    
    print(f"\nFiles saved:")
    print(f"  All results: {results_file}")
    print(f"  Working videos: {working_file}")
    print(f"  Download list: {download_list}")
    
    if working_videos:
        print(f"\nWorking videos found:")
        for i, video in enumerate(working_videos[:5], 1):
            title = video.get('title', 'Unknown title')
            print(f"  {i}. {title[:80]}...")
            print(f"     URL: {video['url']}")
        
        if len(working_videos) > 5:
            print(f"  ... and {len(working_videos) - 5} more")
    
    return working_videos

def create_analysis_plan(working_videos: List[Dict]):
    """Create analysis plan for downloaded videos"""
    print("\n" + "=" * 60)
    print("VIDEO ANALYSIS PLAN")
    print("=" * 60)
    
    if not working_videos:
        print("\nNo working videos found. Analysis plan cannot be created.")
        return
    
    print(f"\nWith {len(working_videos)} working videos, we can:")
    print("\n1. FRAME EXTRACTION:")
    print("   • Extract frames every 2 seconds from each video")
    print("   • Identify frames containing clear LCARS screens")
    print("   • Create frame database with timestamps")
    
    print("\n2. TIMING ANALYSIS:")
    print("   • Measure animation durations (fades, transitions)")
    print("   • Calculate pulse rates for status indicators")
    print("   • Document state change animation timing")
    
    print("\n3. COLOR ANALYSIS:")
    print("   • Extract exact RGB values from LCARS screens")
    print("   • Map colors to departments/functions")
    print("   • Calculate contrast ratios for attention analysis")
    
    print("\n4. LAYOUT ANALYSIS:")
    print("   • Document quadrant usage in different contexts")
    print("   • Analyze information hierarchy in screens")
    print("   • Identify shared function patterns")
    
    print("\n5. EMERGENCY PROTOCOLS:")
    print("   • Document red alert visual changes")
    print("   • Analyze emergency attention direction")
    print("   • Compare normal vs. emergency layouts")
    
    print("\nRequired tools:")
    print("   • pytubefix for video downloading")
    print("   • OpenCV for frame extraction")
    print("   • Image processing libraries")
    print("   • Our LCARS analysis framework")

def main():
    """Main function"""
    print("LCARS Video Search and Analysis Planner")
    print("=" * 60)
    
    # Search for working videos
    working_videos = search_for_working_videos()
    
    # Create analysis plan
    create_analysis_plan(working_videos)
    
    print("\n" + "=" * 60)
    print("NEXT STEPS")
    print("=" * 60)
    
    if working_videos:
        print("\n1. Install required tools:")
        print("   pip install pytubefix opencv-python moviepy")
        
        print("\n2. Download videos using:")
        print("   python download_youtube_lcars.py")
        print("   (Update with working video URLs)")
        
        print("\n3. Extract frames for analysis")
        print("   python analyze_lcars_screens.py")
        
        print("\n4. Validate LCARS patterns")
        print("   Compare extracted data with our pattern library")
    else:
        print("\nAlternative approach:")
        print("1. Use the LCARS.org.uk screens we already have")
        print("2. Analyze color and layout patterns from static images")
        print("3. Find TNG episodes on streaming services for manual analysis")
        print("4. Use fan recreations for timing and animation analysis")


if __name__ == "__main__":
    main()