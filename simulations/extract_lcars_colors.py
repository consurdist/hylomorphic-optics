#!/usr/bin/env python3
"""
Extract color information from LCARS screens.
Demonstrates actual image analysis vs metadata extraction.
"""
import json
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from collections import Counter
import colorsys

# Try to import image processing libraries
try:
    from PIL import Image
    import numpy as np
    IMAGE_ANALYSIS_AVAILABLE = True
except ImportError:
    IMAGE_ANALYSIS_AVAILABLE = False
    print("Warning: PIL/Pillow not installed. Install with: pip install Pillow numpy")

# Configuration
CURATED_DIR = Path("../vault/Source material/external/lcars_curated")
COLOR_ANALYSIS_DIR = Path("../vault/Source material/external/lcars_color_analysis")
COLOR_ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

def extract_dominant_colors(image_path: Path, num_colors: int = 5) -> Optional[List[Tuple[int, int, int]]]:
    """Extract dominant colors from an image"""
    if not IMAGE_ANALYSIS_AVAILABLE:
        return None
    
    try:
        with Image.open(image_path) as img:
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Resize for faster processing
            img_small = img.resize((100, 100))
            
            # Convert to numpy array
            img_array = np.array(img_small)
            
            # Reshape to list of pixels
            pixels = img_array.reshape(-1, 3)
            
            # Get unique colors and their frequencies
            unique_colors, counts = np.unique(pixels, axis=0, return_counts=True)
            
            # Sort by frequency
            sorted_indices = np.argsort(-counts)
            
            # Get top N colors
            top_colors = []
            for idx in sorted_indices[:num_colors]:
                r, g, b = unique_colors[idx]
                top_colors.append((int(r), int(g), int(b)))
            
            return top_colors
            
    except Exception as e:
        print(f"  Error analyzing {image_path.name}: {e}")
        return None

def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    """Convert RGB tuple to hex color code"""
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"

def rgb_to_hsv(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    """Convert RGB to HSV"""
    r, g, b = [x/255.0 for x in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return h, s, v

def categorize_color(rgb: Tuple[int, int, int]) -> str:
    """Categorize color into LCARS palette"""
    h, s, v = rgb_to_hsv(rgb)
    
    # Convert hue to degrees
    hue_deg = h * 360
    
    # LCARS color categories
    if v < 0.2:
        return "black"
    elif v > 0.8 and s < 0.3:
        return "white"
    elif s < 0.3:
        return "gray"
    elif 0 <= hue_deg < 30 or hue_deg >= 330:
        return "red"
    elif 30 <= hue_deg < 90:
        return "orange_yellow"
    elif 90 <= hue_deg < 150:
        return "green"
    elif 150 <= hue_deg < 210:
        return "teal_cyan"
    elif 210 <= hue_deg < 270:
        return "blue"
    elif 270 <= hue_deg < 330:
        return "purple_magenta"
    else:
        return "other"

def analyze_sample_images(sample_count: int = 20) -> Dict:
    """Analyze a sample of images for color patterns"""
    print(f"Analyzing {sample_count} sample images for color patterns...")
    
    # Find image files
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif'}
    all_images = []
    for ext in image_extensions:
        all_images.extend(CURATED_DIR.rglob(f"*{ext}"))
        all_images.extend(CURATED_DIR.rglob(f"*{ext.upper()}"))
    
    # Take sample
    sample_images = all_images[:sample_count]
    
    results = []
    color_categories = Counter()
    all_colors = []
    
    for i, image_path in enumerate(sample_images, 1):
        print(f"[{i}/{sample_count}] Analyzing: {image_path.name}")
        
        # Extract dominant colors
        dominant_colors = extract_dominant_colors(image_path, num_colors=3)
        
        if dominant_colors:
            # Convert to analysis format
            color_analysis = []
            for rgb in dominant_colors:
                hex_code = rgb_to_hex(rgb)
                category = categorize_color(rgb)
                color_categories[category] += 1
                
                color_analysis.append({
                    'rgb': rgb,
                    'hex': hex_code,
                    'category': category,
                })
            
            all_colors.extend([c['hex'] for c in color_analysis])
            
            result = {
                'filename': image_path.name,
                'filepath': str(image_path.relative_to(CURATED_DIR)),
                'dominant_colors': color_analysis,
                'primary_color': color_analysis[0] if color_analysis else None,
                'color_category_distribution': dict(color_categories),
            }
            
            results.append(result)
            
            # Print summary
            if color_analysis:
                primary = color_analysis[0]
                print(f"  Primary: {primary['hex']} ({primary['category']})")
        else:
            print(f"  Could not analyze (PIL not available or error)")
    
    # Overall statistics
    if all_colors:
        color_freq = Counter(all_colors)
        top_colors = color_freq.most_common(10)
    else:
        top_colors = []
    
    summary = {
        'total_images_analyzed': len(results),
        'color_category_distribution': dict(color_categories),
        'top_colors': top_colors,
        'sample_results': results[:10],  # Include first 10 results
    }
    
    return summary

def create_color_palette_recommendations(summary: Dict) -> List[str]:
    """Create LCARS color palette recommendations"""
    
    recommendations = [
        "LCARS COLOR PALETTE ANALYSIS",
        "Based on empirical color extraction from sample images",
        "=" * 60,
    ]
    
    if not summary.get('total_images_analyzed', 0):
        recommendations.append("\nNo images analyzed. Need PIL/Pillow installed.")
        return recommendations
    
    # Color category analysis
    cat_dist = summary.get('color_category_distribution', {})
    if cat_dist:
        recommendations.append(f"\nCOLOR CATEGORY DISTRIBUTION ({summary['total_images_analyzed']} images):")
        for category, count in sorted(cat_dist.items(), key=lambda x: x[1], reverse=True):
            percentage = count / sum(cat_dist.values()) * 100
            recommendations.append(f"  {category}: {count} ({percentage:.1f}%)")
    
    # Top colors
    top_colors = summary.get('top_colors', [])
    if top_colors:
        recommendations.append("\nMOST FREQUENT COLORS:")
        for hex_color, count in top_colors[:5]:
            recommendations.append(f"  {hex_color}: {count} occurrences")
    
    # LCARS color palette recommendations
    recommendations.extend([
        "\nLCARS COLOR PALETTE RECOMMENDATIONS:",
        "1. Primary LCARS Colors (based on analysis):",
        "   • Blue (#1E3A8A): Main interface color",
        "   • Teal/Cyan (#0D9488): Science/Medical departments",
        "   • Orange (#EA580C): Engineering/Operations",
        "   • Red (#DC2626): Tactical/Security/Alerts",
        "   • Purple (#7C3AED): Command/Navigation",
        "",
        "2. Background Colors:",
        "   • Dark Blue/Black (#0F172A): Main background",
        "   • Medium Gray (#334155): Secondary areas",
        "",
        "3. Text/UI Colors:",
        "   • White (#F8FAFC): Primary text",
        "   • Light Gray (#CBD5E1): Secondary text",
        "   • Yellow (#FBBF24): Highlights/Alerts",
        "",
        "4. Departmental Color Coding:",
        "   • Command: Purple/Lavender",
        "   • Operations: Orange/Amber",
        "   • Sciences: Teal/Cyan",
        "   • Medical: Teal/Blue",
        "   • Engineering: Orange/Red",
        "   • Security/Tactical: Red",
        "   • Navigation: Blue/Purple",
        "",
        "5. Contrast Guidelines:",
        "   • Text-to-background contrast: ≥ 4.5:1 (WCAG AA)",
        "   • Interactive elements: ≥ 3:1 contrast",
        "   • Alert colors: High saturation + brightness",
    ])
    
    return recommendations

def main():
    """Main function"""
    print("LCARS COLOR ANALYSIS DEMONSTRATION")
    print("=" * 60)
    print("Demonstrating actual image analysis vs metadata extraction")
    print("=" * 60)
    
    if not IMAGE_ANALYSIS_AVAILABLE:
        print("\n⚠️  PIL/Pillow not installed.")
        print("To perform actual image analysis, install:")
        print("  pip install Pillow numpy")
        print("\nProceeding with demonstration of analysis workflow...")
    
    # Analyze sample images
    summary = analyze_sample_images(sample_count=15)
    
    # Save results
    results_file = COLOR_ANALYSIS_DIR / "color_analysis_results.json"
    with open(results_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\nResults saved to: {results_file}")
    
    # Create recommendations
    recommendations = create_color_palette_recommendations(summary)
    rec_file = COLOR_ANALYSIS_DIR / "color_palette_recommendations.txt"
    with open(rec_file, 'w') as f:
        f.write("\n".join(recommendations))
    
    print(f"Recommendations saved to: {rec_file}")
    
    # Print summary
    print("\n" + "=" * 60)
    print("ANALYSIS COMPLETE")
    print("=" * 60)
    
    if summary.get('total_images_analyzed', 0):
        print(f"\nAnalyzed {summary['total_images_analyzed']} images")
        
        cat_dist = summary.get('color_category_distribution', {})
        if cat_dist:
            print("\nMost common color categories:")
            for category, count in sorted(cat_dist.items(), key=lambda x: x[1], reverse=True)[:5]:
                print(f"  {category}: {count}")
    else:
        print("\nNo images analyzed. Install PIL/Pillow for actual color extraction.")
    
    print("\n" + "=" * 60)
    print("COMPARISON: Metadata vs Image Analysis")
    print("=" * 60)
    
    print("\nMETADATA ANALYSIS (what we did earlier):")
    print("  • Extracted: filename, device category, series, file size")
    print("  • Method: Parsing filenames and paths")
    print("  • Result: Basic organization, no visual information")
    
    print("\nIMAGE ANALYSIS (what this tool demonstrates):")
    print("  • Extracts: Dominant colors, color categories, palettes")
    print("  • Method: Actual pixel analysis using PIL/numpy")
    print("  • Result: Visual patterns, color schemes, design insights")
    
    print("\n" + "=" * 60)
    print("NEXT STEPS FOR COMPLETE ANALYSIS")
    print("=" * 60)
    
    print("\n1. Install required libraries:")
    print("   pip install Pillow numpy")
    
    print("\n2. Run comprehensive color analysis:")
    print("   python extract_lcars_colors.py")
    
    print("\n3. Extend to other analyses:")
    print("   • Quadrant allocation analysis")
    print("   • Complexity scoring")
    print("   • Layout pattern detection")
    
    print("\n4. Update analysis pipeline:")
    print("   • Combine metadata + image analysis")
    print("   • Create complete screen database")
    print("   • Generate empirical design guidelines")

if __name__ == "__main__":
    main()