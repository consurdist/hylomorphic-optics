#!/usr/bin/env python3
import os
from pathlib import Path

script_dir = Path(__file__).parent
vault_root = script_dir.parent.parent.parent / "vault"
curated = vault_root / "materials" / "external" / "lcars_curated"
gifs = list(curated.rglob("*.gif"))

print(f"Total GIFs found: {len(gifs)}")
print("=" * 60)

# Check file sizes - animated GIFs are usually larger
size_categories = {"tiny": 0, "small": 0, "medium": 0, "large": 0}

for gif in gifs[:15]:  # Check first 15
    size_kb = gif.stat().st_size / 1024
    
    if size_kb < 10:
        category = "tiny"
    elif size_kb < 50:
        category = "small"
    elif size_kb < 200:
        category = "medium"
    else:
        category = "large"
    
    size_categories[category] += 1
    
    print(f"{gif.name[:50]:50} {size_kb:6.1f} KB ({category})")

print("\n" + "=" * 60)
print("SIZE DISTRIBUTION (first 15 GIFs):")
for category, count in size_categories.items():
    print(f"{category:10}: {count:2} files")

print("\n" + "=" * 60)
print("ANIMATION LIKELIHOOD ANALYSIS:")
print("Single-frame GIFs: Usually < 50 KB")
print("Animated GIFs: Usually > 100 KB")
print("Based on sample, likely mostly single frames")

# Let's also check by reading the files to see if they have animation markers
print("\n" + "=" * 60)
print("MANUAL CHECK OF 3 FILES:")
print("=" * 60)

# Try to read a few files directly
test_files = gifs[:3]
for gif in test_files:
    print(f"\n{gif.name}:")
    try:
        with open(gif, 'rb') as f:
            data = f.read(100)  # Read first 100 bytes
            # Check for GIF header and potential animation markers
            if data[:6] == b'GIF89a':
                print("  Header: GIF89a (supports animation)")
            elif data[:6] == b'GIF87a':
                print("  Header: GIF87a (basic, limited animation)")
            else:
                print(f"  Header: {data[:6]} (unknown)")
            
            # Check for animation markers
            if b'NETSCAPE2.0' in data or b'ANIMEXTS' in data:
                print("  Contains animation extension markers")
            else:
                print("  No animation extension markers found")
    except Exception as e:
        print(f"  Error reading: {e}")