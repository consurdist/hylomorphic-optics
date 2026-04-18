#!/usr/bin/env python3
"""Quick test to analyze a few images and see what we get"""
from pathlib import Path
from PIL import Image
import numpy as np
import json

CURATED_DIR = Path("../vault/Source material/external/lcars_curated")

def analyze_one_image(img_path):
    """Analyze a single image"""
    print(f"\nAnalyzing: {img_path.name}")
    
    try:
        with Image.open(img_path) as img:
            print(f"  Format: {img.format}, Size: {img.size}, Mode: {img.mode}")
            
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
                print(f"  Converted to: {img.mode}")
            
            # Resize for analysis
            img_small = img.resize((50, 50))
            
            # Get pixel data
            img_array = np.array(img_small)
            pixels = img_array.reshape(-1, 3)
            
            # Get unique colors
            unique_colors, counts = np.unique(pixels, axis=0, return_counts=True)
            
            print(f"  Unique colors: {len(unique_colors)}")
            
            # Top 5 colors
            sorted_indices = np.argsort(-counts)[:5]
            print("  Top 5 colors:")
            for idx in sorted_indices:
                r, g, b = unique_colors[idx]
                hex_color = f"#{r:02x}{g:02x}{b:02x}"
                percentage = (counts[idx] / len(pixels)) * 100
                print(f"    {hex_color} - RGB({r},{g},{b}) - {percentage:.1f}%")
                
            return {
                'filename': img_path.name,
                'size': img.size,
                'mode': img.mode,
                'unique_colors': len(unique_colors),
                'top_colors': [
                    {
                        'rgb': [int(r), int(g), int(b)],
                        'hex': f"#{r:02x}{g:02x}{b:02x}",
                        'percentage': float((counts[idx] / len(pixels)) * 100)
                    }
                    for idx in sorted_indices[:3]
                ]
            }
            
    except Exception as e:
        print(f"  ERROR: {e}")
        return None

def main():
    """Test analysis on a few images"""
    print("Quick Color Analysis Test")
    print("=" * 50)
    
    # Find some images
    images = list(CURATED_DIR.rglob("*.jpg"))[:5]
    images.extend(list(CURATED_DIR.rglob("*.png"))[:3])
    images.extend(list(CURATED_DIR.rglob("*.gif"))[:2])
    
    print(f"Found {len(images)} images to test")
    
    results = []
    for img_path in images:
        result = analyze_one_image(img_path)
        if result:
            results.append(result)
    
    # Save results
    output_dir = Path("../vault/Source material/external/test_analysis")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    with open(output_dir / "quick_color_test.json", 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults saved to: {output_dir}/quick_color_test.json")
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    if results:
        total_colors = sum(r['unique_colors'] for r in results)
        avg_colors = total_colors / len(results)
        
        print(f"Images analyzed: {len(results)}")
        print(f"Average unique colors per image: {avg_colors:.0f}")
        
        # Collect all top colors
        all_top_colors = []
        for result in results:
            all_top_colors.extend(result['top_colors'])
        
        # Find most common hex colors
        from collections import Counter
        hex_counter = Counter([c['hex'] for c in all_top_colors])
        
        print("\nMost common colors across all images:")
        for hex_color, count in hex_counter.most_common(5):
            print(f"  {hex_color}: {count} images")
    
    print("\n" + "=" * 50)
    print("VERDICT: Can we do meaningful color analysis?")
    print("=" * 50)
    
    if results and len(results) >= 5:
        print("✅ YES - Images can be analyzed successfully")
        print("\nNext steps:")
        print("1. Run comprehensive analysis on 100+ images")
        print("2. Extract color patterns by device type")
        print("3. Create LCARS color palette from empirical data")
    else:
        print("❌ MAYBE - Need to check image formats and quality")
        print("\nCheck image formats and try different analysis approach")

if __name__ == "__main__":
    main()