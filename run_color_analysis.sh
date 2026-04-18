#!/bin/bash
cd "$(dirname "$0")"
echo "Running LCARS Color Analysis..."
echo "================================"

# Create a simple Python script inline
cat > /tmp/quick_color_analysis.py << 'EOF'
import json
from pathlib import Path
from collections import Counter
from PIL import Image
import colorsys
import time

CURATED_DIR = Path("vault/Source material/external/lcars_curated")
OUTPUT_DIR = Path("vault/Source material/external/color_analysis_results")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def analyze_colors_simple(img_path):
    """Simple color analysis for one image"""
    try:
        with Image.open(img_path) as img:
            # Convert to RGB and resize
            rgb_img = img.convert('RGB')
            small_img = rgb_img.resize((50, 50))
            
            # Get up to 256 most common colors
            colors = small_img.getcolors(maxcolors=256)
            if not colors:
                return None
            
            # Sort by frequency
            colors.sort(key=lambda x: x[0], reverse=True)
            
            # Get top 3 colors
            top_colors = []
            total_pixels = sum(c[0] for c in colors)
            
            for count, (r, g, b) in colors[:3]:
                percentage = (count / total_pixels) * 100
                hex_color = f"#{r:02x}{g:02x}{b:02x}"
                
                # Simple categorization
                h, s, v = [x/255.0 for x in (r, g, b)]
                h, s, v = colorsys.rgb_to_hsv(h, g, b)
                hue_deg = h * 360
                
                if v < 0.2:
                    category = "black"
                elif v > 0.8 and s < 0.3:
                    category = "white"
                elif s < 0.3:
                    category = "gray"
                elif hue_deg < 30 or hue_deg >= 330:
                    category = "red"
                elif hue_deg < 90:
                    category = "orange"
                elif hue_deg < 150:
                    category = "green"
                elif hue_deg < 210:
                    category = "teal"
                elif hue_deg < 270:
                    category = "blue"
                elif hue_deg < 330:
                    category = "purple"
                else:
                    category = "other"
                
                top_colors.append({
                    'rgb': [r, g, b],
                    'hex': hex_color,
                    'percentage': round(percentage, 2),
                    'category': category,
                })
            
            return top_colors
            
    except Exception as e:
        print(f"  Error: {e}")
        return None

# Main analysis
print("Finding images...")
all_images = []
for ext in ['.jpg', '.jpeg', '.png']:
    all_images.extend(CURATED_DIR.rglob(f"*{ext}"))
    all_images.extend(CURATED_DIR.rglob(f"*{ext.upper()}"))

print(f"Found {len(all_images)} images")
print(f"Analyzing first 50 images...")

results = []
color_counter = Counter()
category_counter = Counter()

for i, img_path in enumerate(all_images[:50], 1):
    # Skip macOS resource fork files
    if img_path.name.startswith('._'):
        continue
    if i % 10 == 0:
        print(f"  Processed {i} images...")
    
    colors = analyze_colors_simple(img_path)
    if colors:
        results.append({
            'filename': img_path.name,
            'colors': colors,
        })
        
        for color_info in colors:
            color_counter[color_info['hex']] += 1
            category_counter[color_info['category']] += 1

print(f"\nSuccessfully analyzed {len(results)} images")
print(f"Found {len(color_counter)} unique colors")

# Save results
with open(OUTPUT_DIR / "color_analysis.json", 'w') as f:
    json.dump({
        'total_analyzed': len(results),
        'unique_colors': len(color_counter),
        'top_colors': color_counter.most_common(20),
        'categories': dict(category_counter),
        'sample_results': results[:10],  # First 10 for reference
    }, f, indent=2)

print(f"\nResults saved to: {OUTPUT_DIR}/color_analysis.json")

# Print summary
print("\n=== ANALYSIS SUMMARY ===")
print(f"Images analyzed: {len(results)}")
print(f"Unique colors: {len(color_counter)}")

print("\nTop 5 color categories:")
for category, count in category_counter.most_common(5):
    print(f"  {category}: {count}")

print("\nMost common colors:")
for hex_color, count in color_counter.most_common(5):
    print(f"  {hex_color}: {count}")
EOF

# Run the analysis
python3 /tmp/quick_color_analysis.py

# Clean up
rm -f /tmp/quick_color_analysis.py