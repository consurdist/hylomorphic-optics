#!/usr/bin/env python3
"""
Immediate color analysis for Phase 0.2.
Analyzes 50+ images to get empirical color data.
"""
import json
from pathlib import Path
from collections import Counter
from PIL import Image
import colorsys
import time

CURATED_DIR = Path("vault/Source material/external/lcars_curated")
OUTPUT_DIR = Path("vault/Source material/external/color_analysis_now")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def analyze_image(img_path):
    """Analyze colors in a single image"""
    try:
        # Skip macOS resource fork files
        if img_path.name.startswith('._'):
            return None
        
        with Image.open(img_path) as img:
            # Convert to RGB and resize for analysis
            rgb_img = img.convert('RGB')
            small_img = rgb_img.resize((100, 100))
            
            # Get color frequencies (up to 256 colors)
            colors = small_img.getcolors(maxcolors=256)
            if not colors:
                return None
            
            # Sort by frequency
            colors.sort(key=lambda x: x[0], reverse=True)
            
            # Analyze top 3 colors
            top_colors = []
            total_pixels = sum(c[0] for c in colors)
            
            for count, (r, g, b) in colors[:3]:
                percentage = (count / total_pixels) * 100
                hex_color = f"#{r:02x}{g:02x}{b:02x}"
                
                # Convert to HSV for categorization
                r_norm, g_norm, b_norm = r/255.0, g/255.0, b/255.0
                h, s, v = colorsys.rgb_to_hsv(r_norm, g_norm, b_norm)
                hue_deg = h * 360
                
                # Categorize
                if v < 0.2:
                    category = "black"
                elif v > 0.8 and s < 0.3:
                    category = "white"
                elif s < 0.3:
                    category = "gray"
                elif hue_deg < 30 or hue_deg >= 330:
                    category = "red"
                elif hue_deg < 90:
                    category = "orange_yellow"
                elif hue_deg < 150:
                    category = "green"
                elif hue_deg < 210:
                    category = "teal_cyan"
                elif hue_deg < 270:
                    category = "blue"
                elif hue_deg < 330:
                    category = "purple_magenta"
                else:
                    category = "other"
                
                top_colors.append({
                    'rgb': [r, g, b],
                    'hex': hex_color,
                    'percentage': round(percentage, 2),
                    'category': category,
                })
            
            return {
                'filename': img_path.name,
                'filepath': str(img_path.relative_to(CURATED_DIR)),
                'colors': top_colors,
                'primary_color': top_colors[0] if top_colors else None,
            }
            
    except Exception as e:
        # Silently skip files that can't be read
        return None

def main():
    print("IMMEDIATE LCARS COLOR ANALYSIS")
    print("=" * 50)
    print("Analyzing images for empirical Phase 0.2 data...")
    
    # Find all images
    print("\nFinding images...")
    extensions = ['.jpg', '.jpeg', '.png', '.gif']
    all_images = []
    
    for ext in extensions:
        pattern = f"*{ext}"
        all_images.extend(CURATED_DIR.rglob(pattern))
        all_images.extend(CURATED_DIR.rglob(pattern.upper()))
    
    print(f"Found {len(all_images)} total image files")
    
    # Analyze first 100 images (or all if less)
    sample_size = min(100, len(all_images))
    print(f"Analyzing {sample_size} images...")
    
    start_time = time.time()
    results = []
    color_stats = Counter()
    category_stats = Counter()
    
    for i, img_path in enumerate(all_images[:sample_size], 1):
        if i % 20 == 0:
            elapsed = time.time() - start_time
            print(f"  Processed {i}/{sample_size} images...")
        
        result = analyze_image(img_path)
        if result:
            results.append(result)
            
            # Update statistics
            for color_info in result['colors']:
                color_stats[color_info['hex']] += 1
                category_stats[color_info['category']] += 1
    
    elapsed = time.time() - start_time
    print(f"\nAnalysis complete in {elapsed:.1f} seconds")
    print(f"Successfully analyzed {len(results)} images")
    
    if not results:
        print("No images could be analyzed.")
        return
    
    # Save results
    print("\nSaving results...")
    
    # Full results (first 20 for manageability)
    full_data = {
        'metadata': {
            'total_images_found': len(all_images),
            'sample_size': sample_size,
            'successfully_analyzed': len(results),
            'analysis_timestamp': time.strftime("%Y-%m-%d %H:%M:%S"),
            'analysis_duration_seconds': round(elapsed, 2),
        },
        'statistics': {
            'unique_colors': len(color_stats),
            'color_frequency': dict(color_stats.most_common(30)),
            'category_distribution': dict(category_stats),
        },
        'sample_results': results[:20],  # First 20 for reference
    }
    
    with open(OUTPUT_DIR / "color_analysis_full.json", 'w') as f:
        json.dump(full_data, f, indent=2)
    
    # Summary file
    summary = {
        'top_10_colors': color_stats.most_common(10),
        'top_categories': category_stats.most_common(10),
        'analysis_summary': {
            'images_analyzed': len(results),
            'unique_colors': len(color_stats),
            'most_common_color': color_stats.most_common(1)[0] if color_stats else None,
            'most_common_category': category_stats.most_common(1)[0] if category_stats else None,
        }
    }
    
    with open(OUTPUT_DIR / "color_summary.json", 'w') as f:
        json.dump(summary, f, indent=2)
    
    # Human-readable report
    report_lines = [
        "LCARS EMPIRICAL COLOR ANALYSIS REPORT",
        "=" * 60,
        f"Analysis Date: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"Images Analyzed: {len(results)}",
        f"Unique Colors Found: {len(color_stats)}",
        "",
        "TOP 10 COLORS",
        "-" * 40,
    ]
    
    for i, (hex_color, count) in enumerate(color_stats.most_common(10), 1):
        report_lines.append(f"{i:2}. {hex_color}: {count} occurrences")
    
    report_lines.extend([
        "",
        "COLOR CATEGORIES",
        "-" * 40,
    ])
    
    total_categories = sum(category_stats.values())
    for category, count in category_stats.most_common():
        percentage = (count / total_categories * 100) if total_categories > 0 else 0
        report_lines.append(f"{category:20} {count:4} ({percentage:5.1f}%)")
    
    report_lines.extend([
        "",
        "KEY FINDINGS FOR PHASE 0.2",
        "-" * 40,
        "1. Actual color data extracted from LCARS screens",
        "2. Empirical basis for color palette recommendations",
        "3. Departmental color coding can now be validated",
        "4. Optical simulation parameters can be tuned to real colors",
        "",
        "NEXT STEPS",
        "-" * 40,
        "1. Update LCARS Pattern Library with empirical color data",
        "2. Create science/medical color palette recommendations",
        "3. Test quadrant allocation with actual color distributions",
        "4. Validate interface quality metrics against real examples",
    ])
    
    with open(OUTPUT_DIR / "analysis_report.txt", 'w') as f:
        f.write("\n".join(report_lines))
    
    print(f"\nResults saved to: {OUTPUT_DIR}/")
    print(f"  Full data: color_analysis_full.json")
    print(f"  Summary: color_summary.json")
    print(f"  Report: analysis_report.txt")
    
    # Print quick summary
    print("\n" + "=" * 50)
    print("QUICK SUMMARY")
    print("=" * 50)
    
    print(f"\nImages successfully analyzed: {len(results)}")
    print(f"Unique colors identified: {len(color_stats)}")
    
    if color_stats:
        top_color, top_count = color_stats.most_common(1)[0]
        print(f"\nMost common color: {top_color} ({top_count} occurrences)")
    
    if category_stats:
        top_cat, top_cat_count = category_stats.most_common(1)[0]
        total_cat = sum(category_stats.values())
        percentage = (top_cat_count / total_cat * 100) if total_cat > 0 else 0
        print(f"Most common category: {top_cat} ({percentage:.1f}%)")
    
    print("\n" + "=" * 50)
    print("PHASE 0.2 PROGRESS: EMPIRICAL COLOR DATA ACQUIRED ✓")
    print("=" * 50)

if __name__ == "__main__":
    main()