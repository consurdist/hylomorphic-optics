#!/usr/bin/env python3
"""
Run tests properly with clean output.
"""
import unittest
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def run_tests():
    """Run all tests with proper output"""
    print("Hylomorphic Optics - Proper Test Runner")
    print("=" * 70)
    
    # Import the test module
    try:
        import test_digital_optics
    except ImportError as e:
        print(f"❌ Could not import test module: {e}")
        return False
    
    # Create test suite
    loader = unittest.TestLoader()
    
    # Load specific test classes
    test_classes = [
        test_digital_optics.TestDigitalOpticsSimulator,
        test_digital_optics.TestInterfaceMedium,
        test_digital_optics.TestInformationTypes,
        test_digital_optics.TestPerformance,
    ]
    
    # Combine all tests
    suite = unittest.TestSuite()
    for test_class in test_classes:
        suite.addTests(loader.loadTestsFromTestCase(test_class))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    print("\nRunning tests with detailed output...\n")
    result = runner.run(suite)
    
    # Print detailed results
    print("\n" + "=" * 70)
    print("TEST RESULTS DETAIL")
    print("=" * 70)
    
    print(f"\nTests run: {result.testsRun}")
    
    if result.failures:
        print(f"\n❌ FAILURES ({len(result.failures)}):")
        for i, (test, traceback) in enumerate(result.failures, 1):
            print(f"\n{i}. {test}")
            print("-" * 40)
            # Show first few lines of traceback
            lines = traceback.strip().split('\n')
            for line in lines[:10]:  # Show first 10 lines
                print(f"   {line}")
            if len(lines) > 10:
                print(f"   ... and {len(lines)-10} more lines")
    
    if result.errors:
        print(f"\n💥 ERRORS ({len(result.errors)}):")
        for i, (test, traceback) in enumerate(result.errors, 1):
            print(f"\n{i}. {test}")
            print("-" * 40)
            lines = traceback.strip().split('\n')
            for line in lines[:10]:
                print(f"   {line}")
            if len(lines) > 10:
                print(f"   ... and {len(lines)-10} more lines")
    
    if not result.failures and not result.errors:
        print("\n✅ ALL TESTS PASSED!")
        return True
    else:
        print(f"\n⚠️ {len(result.failures)} failures, {len(result.errors)} errors")
        return False

def run_example(example_name):
    """Run an example script"""
    print(f"\n{'='*70}")
    print(f"Running example: {example_name}")
    print('='*70)
    
    example_path = os.path.join("examples", example_name)
    if not os.path.exists(example_path):
        print(f"❌ Example not found: {example_path}")
        return False
    
    # Change to simulations directory
    original_dir = os.getcwd()
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        # Import and run the example
        module_name = example_name.replace('.py', '')
        
        # Use importlib to import from examples directory
        import importlib.util
        spec = importlib.util.spec_from_file_location(module_name, example_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Run main function if it exists
        if hasattr(module, 'main'):
            print(f"\nRunning {example_name}.main()...")
            success = module.main()
            print(f"\nExample completed with: {'✅ Success' if success else '❌ Failure'}")
            return success
        else:
            print(f"❌ No main() function found in {example_name}")
            return False
            
    except Exception as e:
        print(f"❌ Error running example: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        os.chdir(original_dir)

def main():
    """Main function"""
    print("Hylomorphic Optics Test Runner")
    print("This runs tests directly without subprocess for cleaner output.")
    print("=" * 70)
    
    # Check dependencies
    try:
        import numpy
        import matplotlib
        print("✅ Dependencies: numpy and matplotlib available")
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("\nInstall with: pip install numpy matplotlib")
        return False
    
    # Run unit tests
    tests_passed = run_tests()
    
    # Run examples (optional)
    print("\n" + "=" * 70)
    print("OPTIONAL: Run Examples")
    print("=" * 70)
    
    run_examples = input("\nRun example scripts? (y/n): ").strip().lower()
    
    examples_passed = True
    if run_examples == 'y':
        examples = ["interface_comparison.py"]  # Skip ray_tracing_demo.py for speed
        
        for example in examples:
            if not run_example(example):
                examples_passed = False
                # Ask if we should continue
                cont = input(f"\n{example} failed. Continue with other tests? (y/n): ").strip().lower()
                if cont != 'y':
                    break
    
    # Summary
    print("\n" + "=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)
    
    if tests_passed:
        print("✅ Unit tests: PASSED")
    else:
        print("❌ Unit tests: FAILED")
    
    if run_examples == 'y':
        if examples_passed:
            print("✅ Examples: PASSED")
        else:
            print("❌ Examples: FAILED")
    else:
        print("⚠️  Examples: SKIPPED")
    
    overall = tests_passed and (run_examples != 'y' or examples_passed)
    
    if overall:
        print("\n🎉 All checks passed! Hylomorphic Optics framework is ready.")
    else:
        print("\n⚠️ Some checks failed. See details above.")
    
    return overall

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)