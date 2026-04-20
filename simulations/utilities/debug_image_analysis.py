#!/usr/bin/env python3
"""Debug why images aren't being analyzed"""
from pathlib import Path
from PIL import Image

script_dir = Path(__file__).parent
vault_root = script_dir.parent.parent.parent / "vault"
CURATED_DIR = vault_root / "materials" / "external" / "lcars_curated"

# Test a few images directly
test_images = [
    "devices/others/29th_Century_tricorder.jpg",
    "devices/others/LCARS_Voyager_Memorial_Radiation_Detector.jpg",
    "devices/others/LCARS_DS9_Inside_a_Starfleet_Padd.jpg",
]

print("Testing image analysis...")
print("=" * 50)

for img_rel_path in test_images:
    img_path = CURATED_DIR / img_rel_path
    print(f"\nTesting: {img_path.name}")
    
    if not img_path.exists():
        print(f"  ✗ File doesn't exist: {img_path}")
        continue
    
    print(f"  File size: {img_path.stat().st_size / 1024:.1f} KB")
    
    try:
        with Image.open(img_path) as img:
            print(f"  Format: {img.format}")
            print(f"  Size: {img.size} (w={img.size[0]}, h={img.size[1]})")
            print(f"  Mode: {img.mode}")
            
            # Check size filter
            if img.size[0] < 20 or img.size[1] < 20:
                print(f"  ✗ Too small: {img.size}")
            else:
                print(f"  ✓ Size OK")
            
            # Try conversion
            rgb_img = img.convert('RGB')
            print(f"  ✓ Can convert to RGB")
            
            # Try resize
            small_img = rgb_img.resize((100, 100))
            print(f"  ✓ Can resize")
            
            # Try getcolors
            colors = small_img.getcolors(maxcolors=256)
            if colors:
                print(f"  ✓ Got {len(colors)} colors")
                # Check top color
                colors.sort(key=lambda x: x[0], reverse=True)
                count, (r, g, b) = colors[0]
                hex_color = f"#{r:02x}{g:02x}{b:02x}"
                print(f"  Top color: {hex_color} (count={count})")
            else:
                print(f"  ✗ No colors returned")
                
    except Exception as e:
        print(f"  ✗ Error: {e}")

print("\n" + "=" * 50)
print("Checking directory structure...")
print(f"Curated dir exists: {CURATED_DIR.exists()}")
print(f"Curated dir: {CURATED_DIR}")

# List first few files
print("\nFirst 5 files in curated directory:")
for i, f in enumerate(CURATED_DIR.rglob("*")):
    if i >= 5:
        break
    print(f"  {f.relative_to(CURATED_DIR)}")