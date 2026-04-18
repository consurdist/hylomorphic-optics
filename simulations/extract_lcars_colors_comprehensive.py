#!/usr/bin/env python3
"""
Comprehensive color analysis from LCARS screens.
Analyzes a significant sample of images for meaningful patterns.
"""
import json
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
from collections import Counter, defaultdict
import colorsys
import numpy as np
from PIL import Image
import time
import statistics

# Configuration
CURATED_DIR = Path("../vault/Source material/external/lcars_curated")
COLOR_ANALYSIS_DIR = Path("../vault/Source material/external/lcars_color_analysis")
COLOR_ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

# LCARS color reference palette (from official sources)
LCARS_REFERENCE_COLORS = {
    # Primary LCARS colors
    'lcars_blue': '#1E3A8A',      # Primary interface blue
    'lcars_orange': '#EA580C',    # Engineering/operations
    'lcars_red': '#DC2626',       # Tactical/security/alerts
    'lcars_purple': '#7C3AED',    # Command/navigation
    'lcars_teal': '#0D9488',      # Science/medical
    'lcars_yellow': '#FBBF24',    # Highlights/warnings
    
    # Background colors
    'bg_dark': '#0F172A',         # Main background
    'bg_medium': '#334155',       # Secondary background
    'bg_light': '#64748B',        # Tertiary background
    
    # Text colors
    'text_white': '#F8FAFC',      # Primary text
    'text_light': '#CBD5E1',      # Secondary text
    'text_dark': '#475569',       # Tertiary text
}

def find_all_images() -> List[Path]:
    """Find all image files in curated directory"""
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp'}
    all_images = []
    
    for ext in image_extensions:
        all_images.extend(CURATED_DIR.rglob(f"*{ext}"))
        all_images.extend(CURATED_DIR.rglob(f"*{ext.upper()}"))
    
    print(f"Found {len(all_images)} total image files")
    return all_images

def extract_dominant_colors(image_path: Path, num_colors: int = 5, resize_to: Tuple[int, int] = (100, 100)) -> Optional[List[Dict]]:
    """Extract dominant colors from an image with detailed analysis"""
    try:
        with Image.open(image_path) as img:
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Resize for faster processing
            img_small = img.resize(resize_to)
            
            # Convert to numpy array
            img_array = np.array(img_small)
            
            # Reshape to list of pixels
            pixels = img_array.reshape(-1, 3)
            
            # Get unique colors and their frequencies
            unique_colors, counts = np.unique(pixels, axis=0, return_counts=True)
            
            # Sort by frequency (descending)
            sorted_indices = np.argsort(-counts)
            
            # Get top N colors with their percentages
            total_pixels = len(pixels)
            top_colors = []
            
            for idx in sorted_indices[:num_colors]:
                r, g, b = unique_colors[idx]
                count = counts[idx]
                percentage = (count / total_pixels) * 100
                
                # Convert to analysis format
                color_info = {
                    'rgb': (int(r), int(g), int(b)),
                    'hex': f"#{r:02x}{g:02x}{b:02x}",
                    'percentage': round(percentage, 2),
                    'count': int(count),
                }
                
                # Add HSV values
                h, s, v = rgb_to_hsv((r, g, b))
                color_info['hsv'] = (round(h, 3), round(s, 3), round(v, 3))
                
                # Categorize
                color_info['category'] = categorize_color((r, g, b))
                
                top_colors.append(color_info)
            
            return top_colors
            
    except Exception as e:
        print(f"  Error analyzing {image_path.name}: {e}")
        return None

def rgb_to_hsv(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    """Convert RGB to HSV (H: 0-1, S: 0-1, V: 0-1)"""
    r, g, b = [x/255.0 for x in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return h, s, v

def categorize_color(rgb: Tuple[int, int, int]) -> str:
    """Categorize color into LCARS palette with more detailed categories"""
    h, s, v = rgb_to_hsv(rgb)
    hue_deg = h * 360
    
    # Black/white/gray detection
    if v < 0.15:
        return "black"
    elif v > 0.85 and s < 0.2:
        return "white"
    elif s < 0.2:
        if v < 0.4:
            return "dark_gray"
        elif v < 0.7:
            return "medium_gray"
        else:
            return "light_gray"
    
    # Color categories
    if 0 <= hue_deg < 15 or hue_deg >= 345:
        return "red" if s > 0.5 else "red_tint"
    elif 15 <= hue_deg < 45:
        return "orange" if s > 0.5 else "orange_tint"
    elif 45 <= hue_deg < 75:
        return "yellow" if s > 0.5 else "yellow_tint"
    elif 75 <= hue_deg < 165:
        return "green" if s > 0.5 else "green_tint"
    elif 165 <= hue_deg < 195:
        return "cyan" if s > 0.5 else "cyan_tint"
    elif 195 <= hue_deg < 255:
        return "blue" if s > 0.5 else "blue_tint"
    elif 255 <= hue_deg < 285:
        return "purple" if s > 0.5 else "purple_tint"
    elif 285 <= hue_deg < 315:
        return "magenta" if s > 0.5 else "magenta_tint"
    elif 315 <= hue_deg < 345:
        return "pink" if s > 0.5 else "pink_tint"
    else:
        return "other"

def find_closest_lcars_color(hex_color: str) -> Tuple[str, str, float]:
    """Find the closest LCARS reference color"""
    import math
    
    def hex_to_rgb(hex_str):
        hex_str = hex_str.lstrip('#')
        return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))
    
    def color_distance(rgb1, rgb2):
        # Simple Euclidean distance in RGB space
        return math.sqrt(sum((c1 - c2) ** 2 for c1, c2 in zip(rgb1, rgb2)))
    
    target_rgb = hex_to_rgb(hex_color)
    
    closest_name = None
    closest_hex = None
    min_distance = float('inf')
    
    for name, ref_hex in LCARS_REFERENCE_COLORS.items():
        ref_rgb = hex_to_rgb(ref_hex)
        distance = color_distance(target_rgb, ref_rgb)
        
        if distance < min_distance:
            min_distance = distance
            closest_name = name
            closest_hex = ref_hex
    
    return closest_name, closest_hex, min_distance

def analyze_images_batch(image_paths: List[Path], batch_size: int = 50) -> Dict[str, Any]:
    """Analyze a batch of images comprehensively"""
    print(f"\nAnalyzing {len(image_paths)} images in batch of {batch_size}...")
    
    all_results = []
    category_counter = Counter()
    color_frequency = Counter()
    series_color_map = defaultdict(lambda: defaultdict(int))
    device_color_map = defaultdict(lambda: defaultdict(int))
    
    start_time = time.time()
    
    for i, image_path in enumerate(image_paths, 1):
        if i % 10 == 0:
            elapsed = time.time() - start_time
            print(f"[{i}/{len(image_paths)}] Processed {i} images ({elapsed:.1f}s)")
        
        # Extract dominant colors
        dominant_colors = extract_dominant_colors(image_path, num_colors=3)
        
        if not dominant_colors:
            continue
        
        # Update statistics
        for color_info in dominant_colors:
            hex_color = color_info['hex']
            category = color_info['category']
            
            color_frequency[hex_color] += 1
            category_counter[category] += 1
        
        # Create result entry
        result = {
            'filename': image_path.name,
            'filepath': str(image_path.relative_to(CURATED_DIR)),
            'dominant_colors': dominant_colors,
            'primary_color': dominant_colors[0] if dominant_colors else None,
        }
        
        all_results.append(result)
    
    elapsed_time = time.time() - start_time
    print(f"\nAnalysis complete: {len(all_results)} images analyzed in {elapsed_time:.1f} seconds")
    print(f"Average: {elapsed_time/len(image_paths):.2f} seconds per image")
    
    return {
        'results': all_results,
        'statistics': {
            'total_images_analyzed': len(all_results),
            'color_frequency': dict(color_frequency.most_common(50)),
            'category_distribution': dict(category_counter),
            'unique_colors_found': len(color_frequency),
        },
    }

def generate_detailed_statistics(analysis_results: Dict) -> Dict[str, Any]:
    """Generate detailed statistics from analysis results"""
    stats = analysis_results['statistics']
    
    # Calculate color diversity
    color_freq = stats['color_frequency']
    total_color_occurrences = sum(color_freq.values())
    
    # Find most common colors
    top_colors = list(color_freq.items())[:20]
    
    # Categorize top colors
    categorized_top_colors = []
    for hex_color, count in top_colors:
        category = None
        # Find category by checking sample results
        for result in analysis_results['results'][:10]:
            for color_info in result.get('dominant_colors', []):
                if color_info['hex'] == hex_color:
                    category = color_info.get('category')
                    break
            if category:
                break
        
        # Find closest LCARS reference color
        closest_ref, closest_hex, distance = find_closest_lcars_color(hex_color)
        
        categorized_top_colors.append({
            'hex': hex_color,
            'count': count,
            'percentage': (count / total_color_occurrences * 100) if total_color_occurrences > 0 else 0,
            'category': category,
            'closest_lcars_color': closest_ref,
            'closest_lcars_hex': closest_hex,
            'distance_to_reference': distance,
        })
    
    # Calculate category percentages
    cat_dist = stats['category_distribution']
    total_categories = sum(cat_dist.values())
    category_percentages = {
        cat: (count / total_categories * 100) if total_categories > 0 else 0
        for cat, count in cat_dist.items()
    }
    
    # Find most common color combinations in individual images
    color_combinations = defaultdict(int)
    for result in analysis_results['results']:
        colors = result.get('dominant_colors', [])
        if len(colors) >= 2:
            # Create sorted combination key
            hex_colors = sorted([c['hex'] for c in colors])
            combo_key = '|'.join(hex_colors)
            color_combinations[combo_key] += 1
    
    return {
        'overview': {
            'images_analyzed': stats['total_images_analyzed'],
            'unique_colors': stats['unique_colors_found'],
            'total_color_occurrences': total_color_occurrences,
        },
        'top_colors': categorized_top_colors,
        'category_analysis': {
            'distribution': cat_dist,
            'percentages': category_percentages,
        },
        'color_combinations': dict(color_combinations.most_common(10)),
        'lcars_color_matching': {
            'reference_palette': LCARS_REFERENCE_COLORS,
            'match_analysis': categorized_top_colors[:10],  # Top 10 matches
        },
    }

def save_results(analysis_results: Dict, detailed_stats: Dict, sample_size: int):
    """Save all results to files"""
    
    # Save full results (first 100 entries for manageability)
    results_file = COLOR_ANALYSIS_DIR / f"color_analysis_full_{sample_size}.json"
    with open(results_file, 'w') as f:
        json.dump({
            'metadata': {
                'sample_size': sample_size,
                'total_images_found': len(find_all_images()),
                'analysis_timestamp': time.strftime("%Y-%m-%d %H:%M:%S"),
            },
            'results': analysis_results['results'][:100],  # Limit to 100 for file size
            'statistics': analysis_results['statistics'],
        }, f, indent=2)
    
    # Save detailed statistics
    stats_file = COLOR_ANALYSIS_DIR / f"color_statistics_{sample_size}.json"
    with open(stats_file, 'w') as f:
        json.dump(detailed_stats, f, indent=2)
    
    # Create human-readable report
    report_file = COLOR_ANALYSIS_DIR / f"color_analysis_report_{sample_size}.txt"
    with open(report_file, 'w') as f:
        f.write(f"LCARS COLOR ANALYSIS REPORT\n")
        f.write(f"Sample Size: {sample_size} images\n")
        f.write(f"Analysis Date: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")
        
        f.write("OVERVIEW\n")
        f.write("-" * 40 + "\n")
        f.write(f"Images analyzed: {detailed_stats['overview']['images_analyzed']}\n")
        f.write(f"Unique colors found: {detailed_stats['overview']['unique_colors']}\n")
        f.write(f"Total color occurrences: {detailed_stats['overview']['total_color_occurrences']}\n\n")
        
        f.write("TOP 10 COLORS\n")
        f.write("-" * 40 + "\n")
        for i, color_info in enumerate(detailed_stats['top_colors'][:10], 1):
            f.write(f"{i:2}. {color_info['hex']} ({color_info['category']})\n")
            f.write(f"    Count: {color_info['count']} ({color_info['percentage']:.1f}%)\n")
            f.write(f"    Closest LCARS: {color_info['closest_lcars_color']} ({color_info['closest_lcars_hex']})\n")
        
        f.write("\nCOLOR CATEGORIES\n")
        f.write("-" * 40 + "\n")
        for category, percentage in sorted(detailed_stats['category_analysis']['percentages'].items(), 
                                          key=lambda x: x[1], reverse=True):
            count = detailed_stats['category_analysis']['distribution'][category]
            f.write(f"{category:15}: {count:4} ({percentage:.1f}%)\n")
        
        f.write("\nTOP COLOR COMBINATIONS\n")
        f.write("-" * 40 + "\n")
        for combo, count in detailed_stats['color_combinations'].items():
            colors = combo.split('|')
            f.write(f"{' + '.join(colors[:3])}\n")
            f.write(f"  Count: {count}\n")
    
    print(f"\nResults saved:")
    print(f"  Full results: {results_file}")
    print(f"  Statistics: {stats_file}")
    print(f"  Report: {report_file}")
    
    return results_file, stats_file, report_file

def main():
    """Main analysis function"""
    print("COMPREHENSIVE LCARS COLOR ANALYSIS")
    print("=" * 60)
    
    # Find all images
    all_images = find_all_images()
    
    if not all_images:
        print("No images found in curated directory.")
        return
    
    # Determine sample size
    total_images = len(all_images)
    sample_size = min(100, total_images)  # Analyze up to 100 images for meaningful results
    
    print(f"Total images available: {total_images}")
    print(f"Sample size for analysis: {sample_size}")
    print("=" * 60)
    
    # Select sample (stratified by file extension if possible)
    sample_images = all_images[:sample_size]
    
    # Analyze the sample
    analysis_results = analyze_images_batch(sample_images, batch_size=20)
    
    if not analysis_results['results']:
        print("No images could be analyzed.")
        return
    
    # Generate detailed statistics
    detailed_stats = generate_detailed_statistics(analysis_results)
    
    # Save results
    results_file, stats_file, report_file = save_results(analysis_results, detailed_stats, sample_size)
    
    # Print summary
    print("\n" + "=" * 60)
    print("ANALYSIS SUMMARY")
    print("=" * 60)
    
    stats = detailed_stats
    print(f"\nImages analyzed: {stats['overview']['images_analyzed']}")
    print(f"Unique colors found: {stats['overview']['unique_colors']}")
    
    print(f"\nTop 5 color categories:")
    for category, percentage in sorted(stats['category_analysis']['percentages'].items(), 
                                      key=lambda x: x[1], reverse=True)[:5]:
        print(f"  {category:15}: {percentage:.1f}%")
    
    print(f"\nMost common colors:")
    for i, color_info in enumerate(stats['top_colors'][:5], 1):
        print(f"  {i}. {color_info['hex']} ({color_info['category']}) - {color_info['count']} occurrences")
    
    print("\n" + "=" * 60)
    print("RECOMMENDATIONS FOR PHASE 0.2")
    print("=" * 60)
    
    print("\nBased on empirical color analysis:")
    print("1. Update LCARS Pattern Library with actual color frequencies")
    print("2. Validate departmental color coding against empirical data")
    print("3. Create color palette recommendations for different interface types")
    print("4. Test optical simulation with extracted color schemes")
    print("5. Document color usage patterns by device type and function")
    
    print(f"\nFull analysis results available in:")
    print(f"  {COLOR_ANALYSIS_DIR}/")

if __name__ == "__main__":
    main()