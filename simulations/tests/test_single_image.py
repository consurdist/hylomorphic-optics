#!/usr/bin/env python3
"""Test a single image to see if we can analyze it"""
from pathlib import Path
from PIL import Image

# Test one specific image
script_dir = Path(__file__).parent
vault_root = script_dir.parent.parent.parent / "vault"
img_path = vault_root / "materials" / "external" / "lcars_curated" / "devices" / "others" / "29th_Century_tricorder.jpg"
print(f"Testing: {img_path.name}")
print(f"Exists: {img_path.exists()}")
print(f"Size: {img_path.stat().st_size / 1024:.1f} KB" if img_path.exists() else "File not found")

if img_path.exists():
    try:
        with Image.open(img_path) as img:
            print(f"Format: {img.format}")
            print(f"Size: {img.size}")
            print(f"Mode: {img.mode}")
            
            # Try to get colors
            rgb = img.convert('RGB')
            small = rgb.resize((50, 50))
            
            # This is the key line - let's see what getcolors returns
            colors = small.getcolors(maxcolors=100)
            print(f"getcolors returned: {type(colors)}")
            if colors is None:
                print("getcolors returned None")
            elif colors == []:
                print("getcolors returned empty list")
            else:
                print(f"Got {len(colors)} colors")
                # Sort and show top
                colors.sort(key=lambda x: x[0], reverse=True)
                count, (r, g, b) = colors[0]
                print(f"Top color: RGB({r},{g},{b}) = #{r:02x}{g:02x}{b:02x}")
                
    except Exception as e:
        print(f"Error: {e}")

# Also test the getcolors behavior
print("\n" + "="*50)
print("Testing getcolors behavior...")

# Create a simple test image
test_img = Image.new('RGB', (10, 10), color='red')
colors = test_img.getcolors(maxcolors=10)
print(f"Test image getcolors: {colors}")

# Test with actual image data
small_test = test_img.resize((5, 5))
colors2 = small_test.getcolors(maxcolors=10)
print(f"Resized test getcolors: {colors2}")