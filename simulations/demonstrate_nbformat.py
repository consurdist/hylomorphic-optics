#!/usr/bin/env python3
"""
Demonstrate proper notebook creation using nbformat library.

This is the recommended way to programmatically create Jupyter notebooks.
"""

import sys
import os

# Check if nbformat is available
try:
    import nbformat
    from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell
    HAS_NBFORMAT = True
except ImportError:
    HAS_NBFORMAT = False
    print("nbformat not installed. Install with: pip install nbformat")

def create_nbformat_notebook():
    """Create a notebook using the nbformat library (recommended approach)"""
    
    # Create a new notebook
    nb = new_notebook()
    
    # Add metadata
    nb.metadata = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python", 
            "name": "python3"
        },
        "language_info": {
            "codemirror_mode": {
                "name": "ipython",
                "version": 3
            },
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbconvert_exporter": "python",
            "pygments_lexer": "ipython3",
            "version": "3.12.3"
        }
    }
    
    # Create cells
    cells = [
        new_markdown_cell("""# Proper Notebook Creation Demo

This notebook was created using the `nbformat` library, which is the recommended way to programmatically create Jupyter notebooks.

## Why Use nbformat?

1. **Validates structure**: Ensures notebooks are valid Jupyter format
2. **Handles versioning**: Manages nbformat versions automatically
3. **Clean API**: Simple, readable code for creating notebooks
4. **Future-proof**: Compatible with Jupyter ecosystem updates"""),
        
        new_code_cell("""# Example code cell created with nbformat
print("Hello from a properly created notebook!")

# Calculate something interesting
import math

def digital_refraction(n1, n2, angle_deg):
    \"\"\"Calculate refraction using Snell's Law\"\"\"
    angle_rad = math.radians(angle_deg)
    sin_theta2 = (n1 / n2) * math.sin(angle_rad)
    
    if abs(sin_theta2) <= 1:
        return math.degrees(math.asin(sin_theta2))
    return None  # Total internal reflection

# Test
result = digital_refraction(1.33, 1.8, 45)
if result:
    print(f"Refraction angle: {result:.1f}°")
else:
    print("Total internal reflection")"""),
        
        new_markdown_cell("""## How to Use nbformat

```python
import nbformat
from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell

# Create notebook
nb = new_notebook()

# Add cells
nb.cells = [
    new_markdown_cell("# Title"),
    new_code_cell("print('Hello World')"),
    new_markdown_cell("## Section"),
    new_code_cell("x = 1 + 1\\nprint(f'1 + 1 = {x}')"),
]

# Write to file
with open('notebook.ipynb', 'w') as f:
    nbformat.write(nb, f)
```"""),
        
        new_code_cell("""# Final cell with nbformat info
print(f"nbformat version: {nbformat.__version__}")
print(f"Current notebook nbformat: {nb.nbformat}.{nb.nbformat_minor}")
print("\\nThis notebook demonstrates the proper way to create")
print("Jupyter notebooks programmatically.")""")
    ]
    
    nb.cells = cells
    
    return nb

def main():
    """Demonstrate proper notebook creation"""
    
    print("Notebook Creation Demo")
    print("=" * 60)
    
    if not HAS_NBFORMAT:
        print("Installing nbformat...")
        os.system("pip install nbformat -q")
        import nbformat
        from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell
        print("✓ nbformat installed")
    
    # Create notebook using nbformat
    print("\\nCreating notebook with nbformat...")
    notebook = create_nbformat_notebook()
    
    # Save to file
    output_path = "notebooks/NBFormat_Demo.ipynb"
    with open(output_path, "w") as f:
        nbformat.write(notebook, f)
    
    print(f"✓ Notebook created: {output_path}")
    print(f"✓ Total cells: {len(notebook.cells)}")
    
    # Verify it can be read back
    try:
        with open(output_path, "r") as f:
            loaded = nbformat.read(f, as_version=4)
        print("✓ Notebook can be loaded back (valid structure)")
    except Exception as e:
        print(f"✗ Error loading notebook: {e}")
    
    print("\\nSummary:")
    print("-" * 40)
    print("For Phase 0 notebooks and future work, always use:")
    print("1. `import nbformat` to create notebooks")
    print("2. `nbformat.write()` to save notebooks")
    print("3. This ensures valid, compatible notebook files")
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)