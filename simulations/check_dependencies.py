#!/usr/bin/env python3
"""
Check dependencies for Hylomorphic Optics simulations.
"""
import sys
import subprocess
import importlib

def check_package(package_name, pip_name=None):
    """Check if a Python package is installed"""
    try:
        importlib.import_module(package_name)
        return True
    except ImportError:
        return False

def get_install_command(package_name):
    """Get install command for a package"""
    return f"pip install {package_name}"

def main():
    """Check all dependencies"""
    print("Hylomorphic Optics - Dependency Check")
    print("=" * 60)
    
    # Core dependencies
    core_deps = [
        ("numpy", "numpy", "Numerical computation and arrays"),
        ("matplotlib", "matplotlib", "Plotting and visualization"),
    ]
    
    # Optional dependencies
    optional_deps = [
        ("nbformat", "nbformat", "Jupyter notebook creation (optional)"),
        ("marimo", "marimo", "Reactive notebooks (optional)"),
        ("jupyter", "jupyter", "Jupyter notebooks (optional)"),
    ]
    
    all_installed = True
    core_installed = True
    
    print("\nCore Dependencies (required for simulation):")
    print("-" * 40)
    for import_name, pip_name, description in core_deps:
        if check_package(import_name):
            print(f"✅ {import_name:15} - {description}")
        else:
            print(f"❌ {import_name:15} - {description}")
            print(f"   Install: {get_install_command(pip_name)}")
            core_installed = False
            all_installed = False
    
    print("\nOptional Dependencies:")
    print("-" * 40)
    for import_name, pip_name, description in optional_deps:
        if check_package(import_name):
            print(f"✅ {import_name:15} - {description}")
        else:
            print(f"⚠️  {import_name:15} - {description} (optional)")
            print(f"   Install: {get_install_command(pip_name)}")
    
    print("\n" + "=" * 60)
    
    if not core_installed:
        print("\n❌ Core dependencies missing!")
        print("\nTo install all core dependencies:")
        print("  pip install numpy matplotlib")
        print("\nFor full functionality (including notebooks):")
        print("  pip install numpy matplotlib nbformat marimo jupyter")
        return False
    
    print("\n✅ All core dependencies installed!")
    
    # Test basic imports
    print("\nTesting imports...")
    try:
        import numpy as np
        import matplotlib.pyplot as plt
        print("✅ numpy and matplotlib import successfully")
        
        # Try to import our simulator
        from digital_optics_simulator import DigitalOpticsSimulator
        print("✅ Hylomorphic Optics simulator imports successfully")
        
        # Initialize simulator (basic test)
        simulator = DigitalOpticsSimulator()
        print(f"✅ Simulator initialized with {len(simulator.media)} interface media types")
        
    except Exception as e:
        print(f"❌ Import test failed: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("✅ Dependency check passed!")
    print("\nYou can now run:")
    print("  python run_simple_tests.py    # Basic functionality tests")
    print("  python run_all_examples.py    # Full examples (requires dependencies)")
    print("\nOr explore with notebooks:")
    print("  jupyter notebook notebooks/Digital_Optics_Phase0.ipynb")
    print("  marimo edit digital_optics_marimo.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)