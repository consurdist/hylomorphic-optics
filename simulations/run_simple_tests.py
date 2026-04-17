#!/usr/bin/env python3
"""
Run simple tests that don't require external dependencies.
"""
import sys
import os
import json
from pathlib import Path

def check_file_structure():
    """Check that all expected files exist"""
    print("Checking file structure...")
    
    expected_files = [
        # Core files
        ("digital_optics_simulator.py", True),
        ("README.md", True),
        
        # Examples directory
        ("examples/interface_comparison.py", True),
        ("examples/ray_tracing_demo.py", True),
        
        # Notebooks
        ("notebooks/Digital_Optics_Phase0.ipynb", True),
        ("digital_optics_marimo.py", True),
        
        # Tests and runners
        ("test_digital_optics.py", True),
        ("run_all_examples.py", True),
        ("check_dependencies.py", True),
        ("run_simple_tests.py", True),
    ]
    
    all_exist = True
    for file_path, required in expected_files:
        if Path(file_path).exists():
            print(f"  ✅ {file_path}")
        else:
            if required:
                print(f"  ❌ {file_path} (missing, required)")
                all_exist = False
            else:
                print(f"  ⚠️  {file_path} (missing, optional)")
    
    return all_exist

def check_notebook_validity():
    """Check that notebooks have valid JSON structure"""
    print("\nChecking notebook validity...")
    
    notebook_path = "notebooks/Digital_Optics_Phase0.ipynb"
    if not Path(notebook_path).exists():
        print(f"  ❌ Notebook not found: {notebook_path}")
        return False
    
    try:
        with open(notebook_path, 'r') as f:
            notebook = json.load(f)
        
        # Check required fields
        required_fields = ["cells", "metadata", "nbformat", "nbformat_minor"]
        for field in required_fields:
            if field not in notebook:
                print(f"  ❌ Notebook missing field: {field}")
                return False
        
        print(f"  ✅ Notebook valid: nbformat {notebook['nbformat']}.{notebook['nbformat_minor']}")
        print(f"  ✅ Contains {len(notebook['cells'])} cells")
        
        # Count cell types
        code_cells = sum(1 for cell in notebook["cells"] if cell.get("cell_type") == "code")
        markdown_cells = sum(1 for cell in notebook["cells"] if cell.get("cell_type") == "markdown")
        
        print(f"  ✅ Cell types: {code_cells} code, {markdown_cells} markdown")
        return True
        
    except json.JSONDecodeError as e:
        print(f"  ❌ Invalid JSON: {e}")
        return False
    except Exception as e:
        print(f"  ❌ Error reading notebook: {e}")
        return False

def check_marimo_structure():
    """Check marimo notebook structure"""
    print("\nChecking marimo notebook...")
    
    marimo_path = "digital_optics_marimo.py"
    if not Path(marimo_path).exists():
        print(f"  ❌ Marimo notebook not found: {marimo_path}")
        return False
    
    try:
        with open(marimo_path, 'r') as f:
            content = f.read()
        
        # Basic checks
        if "import marimo" in content:
            print("  ✅ Contains marimo import")
        else:
            print("  ⚠️  No marimo import found")
        
        if "@app.cell" in content:
            print("  ✅ Contains marimo cell decorators")
        else:
            print("  ⚠️  No marimo cell decorators found")
        
        if "app = marimo.App" in content:
            print("  ✅ Marimo app defined")
        else:
            print("  ⚠️  No marimo app definition found")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error reading marimo notebook: {e}")
        return False

def check_simulator_structure():
    """Check simulator module structure without importing"""
    print("\nChecking simulator structure...")
    
    simulator_path = "digital_optics_simulator.py"
    if not Path(simulator_path).exists():
        print(f"  ❌ Simulator not found: {simulator_path}")
        return False
    
    try:
        with open(simulator_path, 'r') as f:
            content = f.read()
        
        # Check for key components
        checks = [
            ("class DigitalOpticsSimulator", "Main simulator class"),
            ("class InterfaceMedium", "Interface medium class"),
            ("class InformationRay", "Information ray class"),
            ("class InformationType", "Information type enum"),
            ("def snells_law", "Snell's Law implementation"),
            ("def lensmakers_equation", "Lensmaker's Equation"),
            ("def calculate_aberrations", "Aberration calculation"),
        ]
        
        all_found = True
        for pattern, description in checks:
            if pattern in content:
                print(f"  ✅ {description}")
            else:
                print(f"  ❌ Missing: {description}")
                all_found = False
        
        return all_found
        
    except Exception as e:
        print(f"  ❌ Error reading simulator: {e}")
        return False

def check_example_structure():
    """Check example scripts structure"""
    print("\nChecking examples...")
    
    examples = [
        ("interface_comparison.py", "Interface comparison example"),
        ("ray_tracing_demo.py", "Ray tracing demo"),
    ]
    
    all_good = True
    for filename, description in examples:
        path = Path("examples") / filename
        if not path.exists():
            print(f"  ❌ {description} not found: {path}")
            all_good = False
            continue
        
        try:
            with open(path, 'r') as f:
                content = f.read()
            
            # Basic checks
            if "def main()" in content or "if __name__" in content:
                print(f"  ✅ {description} has proper structure")
            else:
                print(f"  ⚠️  {description} may be incomplete")
                
        except Exception as e:
            print(f"  ❌ Error reading {description}: {e}")
            all_good = False
    
    return all_good

def main():
    """Run all simple tests"""
    print("Hylomorphic Optics - Simple Structure Tests")
    print("=" * 60)
    print("These tests check file structure and validity without")
    print("requiring numpy or other external dependencies.")
    print()
    
    tests = [
        ("File Structure", check_file_structure),
        ("Jupyter Notebook", check_notebook_validity),
        ("Marimo Notebook", check_marimo_structure),
        ("Simulator Structure", check_simulator_structure),
        ("Examples Structure", check_example_structure),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * 40)
        try:
            success = test_func()
            results.append((test_name, success))
            if success:
                print(f"✅ {test_name} passed")
            else:
                print(f"❌ {test_name} failed")
        except Exception as e:
            print(f"💥 {test_name} errored: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    total = len(results)
    passed = sum(1 for _, success in results if success)
    failed = total - passed
    
    print(f"Total tests: {total}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    
    if failed > 0:
        print("\nFailed tests:")
        for test_name, success in results:
            if not success:
                print(f"  • {test_name}")
    
    # Recommendations
    print("\n" + "=" * 60)
    print("NEXT STEPS")
    print("=" * 60)
    
    if passed == total:
        print("✅ All structure tests passed!")
        print("\nTo run simulations, install dependencies:")
        print("  pip install numpy matplotlib")
        print("\nThen run:")
        print("  python check_dependencies.py   # Verify installation")
        print("  python run_all_examples.py     # Run full examples")
    else:
        print("⚠️ Some structure tests failed.")
        print("\nCheck the failed tests above for issues.")
        print("Basic file structure should be fixed before proceeding.")
    
    print("\nFor notebook exploration (no numpy required):")
    print("  View the Jupyter notebook structure")
    print("  Check marimo notebook for reactive components")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)