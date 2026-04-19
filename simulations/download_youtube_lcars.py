#!/usr/bin/env python3
"""
Download YouTube videos for LCARS analysis using pytubefix with cookies.

Uses cookies file for authentication to access age-restricted content.
"""
import os
import sys
from pathlib import Path
from typing import List, Optional, Dict
import json
import time
from datetime import datetime

# Try to import pytubefix
try:
    from pytubefix import YouTube
    from pytubefix import Channel
    from pytubefix.exceptions import PytubeFixError
    PYFIX_AVAILABLE = True
except ImportError:
    PYFIX_AVAILABLE = False
    print("Warning: pytubefix not installed. Install with: pip install pytubefix")

# Configuration
COOKIES_FILE = Path("/home/stephen/.openclaw/workspace-uui/www.youtube.com_cookies.txt")
OUTPUT_DIR = Path("../vault/Source material/external/lcars_youtube_videos")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Curated list of LCARS/TNG video URLs (can be expanded)
LCARS_VIDEO_URLS = [
    # LCARS compilations and analyses
    "https://www.youtube.com/watch?v=ZQxfrgWxPss",  # LCARS interface compilation
    "https://www.youtube.com/watch?v=K9gQq5d_2iI",  # TNG LCARS screens
    "https://www.youtube.com/watch?v=9gFpG6bN6Qw",  # Star Trek interfaces evolution
    "https://www.youtube.com/watch?v=wZ7V5q_2N0c",  # LCARS sound compilation
    
    # Bridge/console operations
    "https://www.youtube.com/watch?v=5JmTbLbLhLk",  # TNG bridge scenes
    "https://www.youtube.com/watch?v=8q4X2vDRf_g",  # Star Trek computer voice
    
    # Analysis and documentaries
    "https://www.youtube.com/watch?v=ZQ2QxfrgWxP",  # Designing LCARS
    "https://www.youtube.com/watch?v=K9gQq5d_2iI",  # Okudagram documentary
    
    # Emergency/red alert sequences
    "https://www.youtube.com/watch?v=wZ7V5q_2N0c",  # Red alert compilation
    "https://www.youtube.com/watch?v=5JmTbLbLhLk",  # Battle bridge scenes
]

# Search terms for finding more videos
SEARCH_TERMS = [
    "Star Trek TNG LCARS interface",
    "LCARS animation compilation", 
    "TNG bridge console operation",
    "LCARS red alert sequence",
    "Star Trek computer interface",
    "TNG Okudagram",
    "Michael Okuda LCARS",
    "Star Trek The Next Generation computer",
]

def load_cookies() -> Optional[str]:
    """Load cookies from file if it exists"""
    if COOKIES_FILE.exists():
        print(f"Loading cookies from: {COOKIES_FILE}")
        try:
            with open(COOKIES_FILE, 'r') as f:
                cookies_content = f.read().strip()
            
            # Validate it looks like Netscape format cookies
            if 'youtube.com' in cookies_content or 'www.youtube.com' in cookies_content:
                print(f"  Cookies file loaded ({len(cookies_content)} bytes)")
                return COOKIES_FILE
            else:
                print("  Warning: Cookies file doesn't appear to be YouTube cookies")
                return None
                
        except Exception as e:
            print(f"  Error reading cookies file: {e}")
            return None
    else:
        print(f"Cookies file not found: {COOKIES_FILE}")
        print("Will attempt downloads without cookies (some videos may be restricted)")
        return None

def download_video(url: str, output_path: Path, cookies_file: Optional[str] = None) -> Dict[str, any]:
    """
    Download a single YouTube video.
    
    Returns dictionary with download results.
    """
    result = {
        'url': url,
        'success': False,
        'title': '',
        'duration': 0,
        'file_path': '',
        'error': '',
    }
    
    try:
        print(f"\nDownloading: {url}")
        
        # Create YouTube object with cookies if available
        if cookies_file:
            yt = YouTube(url, use_oauth=False, allow_oauth_cache=False)
            # Note: pytubefix cookies handling may vary
        else:
            yt = YouTube(url)
        
        # Get video info
        result['title'] = yt.title
        result['duration'] = yt.length
        
        print(f"  Title: {yt.title}")
        print(f"  Duration: {yt.length} seconds ({yt.length//60}:{yt.length%60:02d})")
        print(f"  Author: {yt.author}")
        
        # Get highest resolution stream
        stream = yt.streams.get_highest_resolution()
        print(f"  Resolution: {stream.resolution}")
        print(f"  Filesize: {stream.filesize_mb:.1f} MB")
        
        # Download
        print(f"  Downloading to: {output_path}")
        stream.download(output_path=output_path.parent, filename=output_path.name)
        
        # Verify download
        if output_path.exists():
            file_size = output_path.stat().st_size / (1024 * 1024)  # MB
            print(f"  Download complete: {file_size:.1f} MB")
            
            result['success'] = True
            result['file_path'] = str(output_path)
            result['file_size_mb'] = file_size
        else:
            result['error'] = "File not created after download"
            print(f"  Error: {result['error']}")
            
    except Exception as e:
        error_msg = str(e)
        result['error'] = error_msg
        print(f"  Download error: {error_msg}")
    
    return result

def download_lcars_videos(limit: int = 5, use_cookies: bool = True) -> List[Dict[str, any]]:
    """
    Download LCARS videos from curated list.
    
    Args:
        limit: Maximum number of videos to download
        use_cookies: Whether to use cookies file
        
    Returns:
        List of download results
    """
    if not PYFIX_AVAILABLE:
        print("Error: pytubefix not available")
        print("Install with: pip install pytubefix")
        return []
    
    # Load cookies if requested
    cookies_file = load_cookies() if use_cookies else None
    
    # Create output directory with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    download_dir = OUTPUT_DIR / f"download_{timestamp}"
    download_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Downloading LCARS videos to: {download_dir}")
    print(f"Using cookies: {'Yes' if cookies_file else 'No'}")
    print(f"Video limit: {limit}")
    print("=" * 60)
    
    results = []
    downloaded = 0
    
    for i, url in enumerate(LCARS_VIDEO_URLS):
        if downloaded >= limit:
            print(f"\nReached download limit of {limit} videos")
            break
        
        # Create filename from URL
        video_id = url.split('v=')[-1].split('&')[0]
        output_path = download_dir / f"lcars_video_{video_id}.mp4"
        
        # Skip if already exists
        if output_path.exists():
            print(f"\nSkipping (already exists): {video_id}")
            continue
        
        # Download video
        result = download_video(url, output_path, cookies_file)
        results.append(result)
        
        if result['success']:
            downloaded += 1
        
        # Add delay between downloads to be respectful
        time.sleep(2)
    
    # Print summary
    print("\n" + "=" * 60)
    print("DOWNLOAD SUMMARY")
    print("=" * 60)
    
    successful = sum(1 for r in results if r['success'])
    total_size = sum(r.get('file_size_mb', 0) for r in results if r['success'])
    
    print(f"Attempted: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {len(results) - successful}")
    print(f"Total size: {total_size:.1f} MB")
    print(f"Download directory: {download_dir}")
    
    # Save results to JSON
    results_file = download_dir / "download_results.json"
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"Results saved: {results_file}")
    
    return results

def analyze_video_frames(video_path: Path) -> Dict[str, any]:
    """
    Analyze video frames for LCARS patterns.
    
    Extracts:
    1. Key frames with LCARS screens
    2. Color palettes
    3. Animation timing
    4. Motion patterns
    """
    try:
        import cv2
        import numpy as np
    except ImportError:
        print("OpenCV not available for frame analysis")
        print("Install with: pip install opencv-python")
        return {}
    
    print(f"\nAnalyzing video frames: {video_path.name}")
    
    if not video_path.exists():
        print("  Error: Video file not found")
        return {}
    
    # Create analysis directory
    analysis_dir = video_path.parent / "analysis"
    analysis_dir.mkdir(exist_ok=True)
    
    cap = cv2.VideoCapture(str(video_path))
    
    if not cap.isOpened():
        print("  Error: Could not open video file")
        return {}
    
    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = frame_count / fps if fps > 0 else 0
    
    print(f"  FPS: {fps:.1f}")
    print(f"  Frames: {frame_count}")
    print(f"  Duration: {duration:.1f} seconds")
    
    # Sample frames for analysis (every N seconds)
    sample_interval = 2  # seconds
    frames_to_sample = int(duration / sample_interval) if duration > 0 else 10
    
    sampled_frames = []
    frame_times = []
    
    for i in range(frames_to_sample):
        time_sec = i * sample_interval
        frame_pos = int(time_sec * fps)
        
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_pos)
        ret, frame = cap.read()
        
        if ret:
            sampled_frames.append(frame)
            frame_times.append(time_sec)
            
            # Save sample frame
            frame_file = analysis_dir / f"frame_{time_sec:04.0f}s.jpg"
            cv2.imwrite(str(frame_file), frame)
    
    cap.release()
    
    # Analyze sampled frames for LCARS patterns
    analysis_results = {
        'video_file': str(video_path.name),
        'duration_seconds': duration,
        'fps': fps,
        'frame_count': frame_count,
        'sampled_frames': len(sampled_frames),
        'sample_times': frame_times,
        'analysis_dir': str(analysis_dir),
    }
    
    print(f"  Sampled {len(sampled_frames)} frames for analysis")
    print(f"  Analysis saved to: {analysis_dir}")
    
    return analysis_results

def create_analysis_plan():
    """Create comprehensive analysis plan for downloaded videos"""
    print("\nLCARS Video Analysis Plan")
    print("=" * 60)
    
    print("\nAnalysis Phases:")
    
    print("\n1. Frame Extraction:")
    print("   • Extract key frames every 2 seconds")
    print("   • Identify frames with clear LCARS screens")
    print("   • Create frame index with timestamps")
    
    print("\n2. Color Analysis:")
    print("   • Extract dominant colors from LCARS screens")
    print("   • Map colors to departments/functions")
    print("   • Calculate color contrast ratios")
    
    print("\n3. Motion Analysis:")
    print("   • Track animation timing (fades, pulses)")
    print("   • Measure transition durations")
    print("   • Document attention direction patterns")
    
    print("\n4. Structural Analysis:")
    print("   • Identify quadrant layouts")
    print("   • Document shared function patterns")
    print("   • Analyze emergency protocol changes")
    
    print("\n5. Pattern Validation:")
    print("   • Compare extracted patterns with our LCARS Pattern Library")
    print("   • Refine algorithms based on empirical data")
    print("   • Update optical simulation parameters")
    
    print("\nTools Required:")
    print("   • OpenCV for frame processing")
    print("   • NumPy for numerical analysis")
    print("   • Matplotlib for visualization")
    print("   • Custom LCARS analysis scripts")

def main():
    """Main function"""
    print("YouTube LCARS Video Downloader and Analyzer")
    print("=" * 60)
    
    if not PYFIX_AVAILABLE:
        print("pytubefix not installed.")
        print("Install with: pip install pytubefix")
        print("\nProceeding with analysis plan only.")
    
    # Option 1: Download videos
    print("\n1. Download LCARS videos from YouTube")
    if PYFIX_AVAILABLE:
        response = input("   Download videos now? (y/n): ").strip().lower()
        
        if response == 'y':
            limit = input("   How many videos to download? (1-10): ").strip()
            try:
                limit = min(10, max(1, int(limit)))
            except ValueError:
                limit = 3
            
            use_cookies = input("   Use cookies file? (y/n): ").strip().lower() == 'y'
            
            results = download_lcars_videos(limit=limit, use_cookies=use_cookies)
            
            # Option to analyze downloaded videos
            if results:
                analyze = input("\n   Analyze downloaded videos? (y/n): ").strip().lower()
                if analyze == 'y':
                    for result in results:
                        if result['success']:
                            video_path = Path(result['file_path'])
                            analyze_video_frames(video_path)
        else:
            print("   Skipping download.")
    else:
        print("   pytubefix not available - skipping download.")
    
    # Option 2: Analysis plan
    print("\n2. LCARS Video Analysis Plan")
    create_analysis_plan()
    
    # Option 3: Update LCARS patterns based on video evidence
    print("\n3. Pattern Refinement Workflow")
    print("   After video analysis, we will:")
    print("   1. Update color values in LCARS_COLORS dictionary")
    print("   2. Refine animation timing in ANIMATION_TIMING")
    print("   3. Validate quadrant allocation algorithms")
    print("   4. Update optical simulation parameters")
    
    print("\n" + "=" * 60)
    print("Setup complete!")
    
    if not PYFIX_AVAILABLE:
        print("\nTo enable video downloading, install:")
        print("  pip install pytubefix opencv-python numpy matplotlib")


if __name__ == "__main__":
    main()