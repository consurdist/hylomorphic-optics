#!/usr/bin/env python3
"""
Check if GIFs are actually animated or just single frames.
"""
from pathlib import Path
from PIL import Image, ImageSequence
import os

script_dir = Path(__file__).parent
vault_root = script_dir.parent.parent.parent / "vault"
CURATED_DIR = vault_root / "materials" / "external" / "lcars_curated"

def check_gif_animation(gif_path: Path):
    """Check if a GIF is animated and return frame count"""
    try:
        with Image.open(gif_path) as img:
            frame_count = 0
            durations = []
            
            # Count frames and get durations
            for frame in ImageSequence.Iterator(img):
                frame_count += 1
                duration = frame.info.get('duration', 100)  # default 100ms
                durations.append(duration)
            
            # Check if durations vary (indicates animation)
            has_varying_durations = len(set(durations)) > 1 if durations else False
            
            return {
                'filename': gif_path.name,
                'path': str(gif_path.relative_to(CURATED_DIR)),
                'frame_count': frame_count,
                'total_duration_ms': sum(durations),
                'has_varying_durations': has_varying_durations,
                'is_animated': frame_count > 1 and has_varying_durations,
                'file_size_kb': gif_path.stat().st_size / 1024,
            }
    except Exception as e:
        return {
            'filename': gif_path.name,
            'error': str(e),
            'is_animated': False,
        }

def main():
    """Main function to check all GIFs"""
    # Find all GIFs
    gif_paths = list(CURATED_DIR.rglob("*.gif"))
    print(f"Found {len(gif_paths)} GIF files")
    print("=" * 60)
    
    # Check each GIF
    results = []
    animated_count = 0
    single_frame_count = 0
    
    for i, gif_path in enumerate(gif_paths[:20]):  # Check first 20
        print(f"[{i+1}/{len(gif_paths[:20])}] Checking: {gif_path.name[:40]}...")
        
        result = check_gif_animation(gif_path)
        results.append(result)
        
        if result.get('is_animated'):
            animated_count += 1
            print(f"  ✓ Animated: {result['frame_count']} frames, {result['total_duration_ms']}ms")
        else:
            single_frame_count += 1
            if 'frame_count' in result:
                print(f"  ✗ Single frame: {result['frame_count']} frame(s)")
            else:
                print(f"  ✗ Error: {result.get('error', 'Unknown error')}")
    
    # Summary
    print("\n" + "=" * 60)
    print("ANIMATION CHECK SUMMARY")
    print("=" * 60)
    print(f"Total GIFs checked: {len(gif_paths[:20])}")
    print(f"Animated GIFs: {animated_count} ({animated_count/len(gif_paths[:20])*100:.1f}%)")
    print(f"Single-frame GIFs: {single_frame_count} ({single_frame_count/len(gif_paths[:20])*100:.1f}%)")
    
    # Show some examples
    print("\nExamples of animated GIFs (if any):")
    animated = [r for r in results if r.get('is_animated')]
    for r in animated[:3]:
        print(f"  • {r['filename']}: {r['frame_count']} frames, {r['total_duration_ms']}ms")
    
    print("\nExamples of single-frame GIFs:")
    single = [r for r in results if not r.get('is_animated') and 'frame_count' in r]
    for r in single[:3]:
        print(f"  • {r['filename']}: {r.get('frame_count', 1)} frame(s)")
    
    # Recommendations
    print("\n" + "=" * 60)
    print("RECOMMENDATIONS")
    print("=" * 60)
    
    if animated_count == 0:
        print("❌ NO ANIMATED GIFS FOUND")
        print("\nAlternative approaches for timing analysis:")
        print("1. Find actual animated LCARS videos on YouTube")
        print("2. Use streaming services to capture TNG episodes")
        print("3. Analyze TNG episode rips for bridge console scenes")
        print("4. Use fan-made LCARS animations for timing reference")
        print("5. Document timing patterns from memory/descriptions")
    else:
        print(f"✅ Found {animated_count} animated GIFs for timing analysis")
        print("\nNext steps:")
        print(f"1. Analyze {animated_count} animated GIFs for timing patterns")
        print("2. Extract transition durations, pulse rates")
        print("3. Create animation timing database")
        print("4. Update LCARS Pattern Library with empirical data")

if __name__ == "__main__":
    main()