#!/usr/bin/env python3
print("Testing PIL import...")
try:
    from PIL import Image
    print("✓ PIL imported successfully")
    
    # List a few files
    from pathlib import Path
    curated = Path("../vault/Source material/external/lcars_curated")
    jpgs = list(curated.rglob("*.jpg"))[:3]
    print(f"\nFound {len(jpgs)} JPG files")
    
    for jpg in jpgs:
        print(f"  {jpg.name}")
        
except ImportError as e:
    print(f"✗ PIL import failed: {e}")
except Exception as e:
    print(f"✗ Error: {e}")