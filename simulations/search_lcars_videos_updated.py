#!/usr/bin/env python3
"""
Search for LCARS/TNG videos with priorities based on curated analysis.

Updated search terms focusing on:
1. Console interfaces (bridge, helm, tactical, engineering)
2. Animation sequences for timing analysis
3. High-quality reference material
4. Functional demonstrations
"""
import requests
import re
from pathlib import Path
from typing import List, Dict, Optional
import json
import time
from urllib.parse import quote_plus

# Configuration
OUTPUT_DIR = Path("../vault/Source material/external/lcars_video_search")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Priority search terms based on curated analysis findings
SEARCH_TERMS = [
    # HIGH PRIORITY: Console interfaces (67% of curated screens)
    "Star Trek TNG bridge console LCARS interface",
    "TNG helm conn station operations",
    "Star Trek tactical console display",
    "TNG engineering control panel",
    "Star Trek operations console screen",
    
    # MEDIUM PRIORITY: Specific functions
    "TNG navigation console interface",
    "Star Trek science station LCARS",
    "TNG medical computer display",
    "Star Trek security console interface",
    
    # ANIMATION PRIORITY: For timing analysis
    "Star Trek LCARS animated sequence",
    "TNG console animation transitions",
    "Star Trek red alert sequence TNG",
    "LCARS screen transitions compilation",
    
    # REFERENCE PRIORITY: High-quality sources
    "Star Trek TNG Okudagram reference",
    "Michael Okuda LCARS design TNG",
    "TNG remastered bridge scenes HD",
    "Star Trek The Next Generation technology",
    
    # DEVICE-SPECIFIC: From curated categories
    "Star Trek tricorder display LCARS",
    "TNG padd computer interface",
    "24th century medical scanner",
    "Starfleet handheld devices TNG",
]

def search_youtube_via_web(query: str, max_results: int = 8) -> List[Dict]:
    """
    Search for YouTube videos via web search.
    Returns list of video info dictionaries.
    """
    print(f"Searching: {query}")
    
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
                'priority': self._determine_priority(query),
                'found_via': 'web_search',
            })
        
        return videos
        
    except Exception as e:
        print(f"  Search error: {e}")
        return []
    
    def _determine_priority(self, query: str) -> str:
        """Determine priority level based on search query"""
        query_lower = query.lower()
        
        if any(term in query_lower for term in ['console', 'bridge', 'helm', 'tactical', 'engineering']):
            return 'HIGH'
        elif any(term in query_lower for term in ['animation', 'sequence', 'transition', 'red alert']):
            return 'HIGH'
        elif any(term in query_lower for term in ['okudagram', 'reference', 'remastered', 'hd']):
            return 'MEDIUM'
        else:
            return 'MEDIUM'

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
    print("Searching for working LCARS/TNG videos (Priority: Consoles & Animation)")
    print("=" * 70)
    
    all_videos = []
    working_videos = []
    
    for query in SEARCH_TERMS:
        print(f"\nQuery: {query}")
        videos = search_youtube_via_web(query, max_results=6)
        
        for video in videos:
            print(f"  Testing [{video.get('priority', 'MEDIUM')}]: {video['url']}")
            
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
    
    # Sort working videos by priority
    working_videos.sort(key=lambda x: {'HIGH': 0, 'MEDIUM': 1, 'LOW': 2}.get(x.get('priority', 'MEDIUM'), 2))
    
    # Save results
    results_file = OUTPUT_DIR / "video_search_results.json"
    with open(results_file, 'w') as f:
        json.dump({
            'search_performed': time.strftime("%Y-%m-%d %H:%M:%S"),
            'search_terms': SEARCH_TERMS,
            'all_videos_found': all_videos,
            'working_videos': working_videos,
            'priorities_explained': {
                'HIGH': 'Console interfaces & animation sequences',
                'MEDIUM': 'Reference material & device-specific',
                'LOW': 'General content',
            }
        }, f, indent=2)
    
    # Save working videos by priority
    high_priority = [v for v in working_videos if v.get('priority') == 'HIGH']
    medium_priority = [v for v in working_videos if v.get('priority') == 'MEDIUM']
    
    if high_priority:
        high_file = OUTPUT_DIR / "high_priority_videos.json"
        with open(high_file, 'w') as f:
            json.dump(high_priority, f, indent=2)
    
    if medium_priority:
        medium_file = OUTPUT_DIR / "medium_priority_videos.json"
        with open(medium_file, 'w') as f:
            json.dump(medium_priority, f, indent=2)
    
    # Create download list for pytubefix
    download_list = OUTPUT_DIR / "videos_to_download.txt"
    with open(download_list, 'w') as f:
        f.write("# Priority order: HIGH first, then MEDIUM\n")
        for video in working_videos:
            f.write(f"{video['url']} # {video.get('priority', 'MEDIUM')}: {video.get('title', '')[:50]}\n")
    
    print("\n" + "=" * 70)
    print("SEARCH COMPLETE")
    print("=" * 70)
    
    print(f"\nResults:")
    print(f"  Total videos found: {len(all_videos)}")
    print(f"  Working videos: {len(working_videos)}")
    print(f"  Success rate: {len(working_videos)/max(len(all_videos),1)*100:.1f}%")
    
    print(f"\nBy priority:")
    print(f"  HIGH priority: {len(high_priority)} (console/animation focus)")
    print(f"  MEDIUM priority: {len(medium_priority)} (reference/device focus)")
    
    print(f"\nFiles saved:")
    print(f"  All results: {results_file}")
    if high_priority:
        print(f"  High priority: {high_file}")
    if medium_priority:
        print(f"  Medium priority: {medium_file}")
    print(f"  Download list: {download_list}")
    
    if working_videos:
        print(f"\nTop working videos:")
        for i, video in enumerate(working_videos[:8], 1):
            title = video.get('title', 'Unknown title')
            priority = video.get('priority', 'MEDIUM')
            print(f"  {i}. [{priority}] {title[:70]}...")
            print(f"     URL: {video['url']}")
        
        if len(working_videos) > 8:
            print(f"  ... and {len(working_videos) - 8} more")
    
    return working_videos, high_priority, medium_priority

def create_curated_informed_plan(high_priority_videos: List[Dict]):
    """Create analysis plan informed by curated data findings"""
    print("\n" + "=" * 70)
    print("CURATED-DATA-INFORMED VIDEO ANALYSIS PLAN")
    print("=" * 70)
    
    if not high_priority_videos:
        print("\nNo high-priority videos found. Using medium-priority or alternative approach.")
        return
    
    print(f"\nWith {len(high_priority_videos)} high-priority videos, focus on:")
    
    print("\n1. CONSOLE INTERFACE ANALYSIS (Priority 1):")
    print("   • Extract console layout patterns from bridge scenes")
    print("   • Document functional organization on operations panels")
    print("   • Compare helm vs tactical vs engineering consoles")
    
    print("\n2. ANIMATION TIMING (Priority 2):")
    print("   • Measure state transition durations")
    print("   • Document alert/status animation sequences")
    print("   • Analyze information flow timing patterns")
    
    print("\n3. COLOR & CONTRAST VALIDATION:")
    print("   • Extract actual color values from TNG screens")
    print("   • Validate departmental color coding consistency")
    print("   • Measure contrast ratios for attention analysis")
    
    print("\n4. QUADRANT ALLOCATION TESTING:")
    print("   • Test our quadrant algorithms against real layouts")
    print("   • Document exceptions and edge cases")
    print("   • Create validation dataset")
    
    print("\n5. EMERGENCY PROTOCOL DOCUMENTATION:")
    print("   • Capture red alert visual transformations")
    print("   • Document emergency attention patterns")
    print("   • Compare normal vs crisis interface states")

def main():
    """Main function"""
    print("LCARS Video Search - Curated Data Informed")
    print("=" * 70)
    print("Priority: Console interfaces & animation sequences")
    print("Based on curated analysis findings")
    print("=" * 70)
    
    # Search for working videos
    working_videos, high_priority, medium_priority = search_for_working_videos()
    
    # Create analysis plan
    create_curated_informed_plan(high_priority)
    
    print("\n" + "=" * 70)
    print("NEXT STEPS")
    print("=" * 70)
    
    if working_videos:
        print("\n1. First, run curated analysis to understand our baseline:")
        print("   python analyze_curated_lcars.py")
        
        print("\n2. Then install video tools:")
        print("   pip install pytubefix opencv-python moviepy")
        
        print("\n3. Download high-priority videos:")
        print("   Update download_youtube_lcars.py with working URLs")
        print("   Focus on console and animation sequences first")
        
        print("\n4. Frame extraction priority:")
        print("   • Console operation sequences")
        print("   • Animation/transition sequences")
        print("   • Emergency protocol demonstrations")
        
    else:
        print("\nALTERNATIVE APPROACH - Work with what we have:")
        print("1. Run comprehensive curated analysis:")
        print("   python analyze_curated_lcars.py")
        
        print("\n2. Extract patterns from static screens:")
        print("   • Console layouts from high-quality screenshots")
        print("   • Color schemes from reference images")
        print("   • Functional organization patterns")
        
        print("\n3. Use animated GIFs for timing analysis:")
        print("   • Frame-by-frame analysis of LCARS animations")
        print("   • Transition timing from GIF sequences")
        print("   • Emergency protocol documentation")
        
        print("\n4. Manual video analysis:")
        print("   • Use streaming services for TNG episode viewing")
        print("   • Manual frame capture for specific sequences")
        print("   • Timing measurements with video editing software")


if __name__ == "__main__":
    main()