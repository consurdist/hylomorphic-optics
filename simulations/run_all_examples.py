#!/usr/bin/env python3
"""
Run all Digital Optics examples and tests.
"""
import subprocess
import sys
import os
from pathlib import Path
import time

def run_test(script_name, description):
    """Run a test script and report results"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Script: {script_name}")
    print('='*60)
    
    start_time = time.time()
    
    try:
        result = subprocess.run(
            [sys.executable, script_name],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            capture_output=True,
            text=True,
            timeout=30  # 30 second timeout
        )
        
        elapsed = time.time() - start_time
        
        if result.returncode == 0:
            print(f"✅ SUCCESS ({elapsed:.1f}s)")
            # Print first few lines of output
            lines = result.stdout.strip().split('\n')
            for line in lines[:5]:
                if line.strip():
                    print(f"  {line}")
            if len(lines) > 5:
                print(f"  ... and {len(lines)-5} more lines")
        else:
            print(f"❌ FAILED ({elapsed:.1f}s)")
            print(f"  Return code: {result.returncode}")
            if result.stderr:
                error_lines = result.stderr.strip().split('\n')
                for line in error_lines[:3]:
                    if line.strip():
                        print(f"  Error: {line}")
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print(f"⏰ TIMEOUT (30s)")
        return False
    except Exception as e:
        print(f"💥 ERROR: {e}")
        return False

def main():
    """Run all examples and tests"""
    print("Digital Optics Simulation Framework - Comprehensive Test Suite")
    print("=" * 70)
    
    # Get list of example files
    examples_dir = Path(__file__).parent / "examples"
    test_dir = Path(__file__).parent
    
    scripts_to_run = [
        # Core tests
        (str(test_dir / "test_digital_optics.py"), "Comprehensive Unit Tests"),
        
        # Examples
        (str(examples_dir / "interface_comparison.py"), "Interface Design Comparison"),
        
        # Note: Ray tracing demo is intensive, run separately if needed
        # (str(examples_dir / "ray_tracing_demo.py"), "Ray Tracing Visualization"),
    ]
    
    # Check if files exist
    valid_scripts = []
    for script_path, description in scripts_to_run:
        if Path(script_path).exists():
            valid_scripts.append((script_path, description))
        else:
            print(f"⚠️  Skipping {description}: {script_path} not found")
    
    # Run all scripts
    results = []
    for script_path, description in valid_scripts:
        success = run_test(script_path, description)
        results.append((description, success))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUITE SUMMARY")
    print("=" * 70)
    
    total = len(results)
    passed = sum(1 for _, success in results if success)
    failed = total - passed
    
    print(f"Total scripts: {total}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    
    if failed > 0:
        print("\nFailed scripts:")
        for description, success in results:
            if not success:
                print(f"  • {description}")
    
    # Check for marimo notebook
    marimo_path = test_dir / "digital_optics_marimo.py"
    if marimo_path.exists():
        print(f"\n📓 Marimo notebook available: {marimo_path.name}")
        print("  Run with: marimo edit digital_optics_marimo.py")
        print("  Or: marimo run digital_optics_marimo.py")
    
    # Check for Jupyter notebook
    notebook_path = test_dir / "notebooks" / "Digital_Optics_Phase0.ipynb"
    if notebook_path.exists():
        print(f"\n📒 Jupyter notebook available: {notebook_path.name}")
        print("  Run with: jupyter notebook notebooks/Digital_Optics_Phase0.ipynb")
    
    # Check for output directories
    output_dirs = [
        test_dir / "output",
        test_dir / "output" / "comparison",
        test_dir / "output" / "ray_tracing",
    ]
    
    existing_outputs = []
    for output_dir in output_dirs:
        if output_dir.exists():
            # Count files
            files = list(output_dir.glob("*"))
            if files:
                existing_outputs.append((output_dir.name, len(files)))
    
    if existing_outputs:
        print("\n📁 Existing output directories:")
        for dir_name, file_count in existing_outputs:
            print(f"  • {dir_name}: {file_count} files")
    
    print("\n" + "=" * 70)
    
    if failed == 0:
        print("🎉 All tests passed! Digital Optics framework is ready.")
        return 0
    else:
        print("⚠️ Some tests failed. Check output above for details.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)