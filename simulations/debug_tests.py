#!/usr/bin/env python3
"""
Debug test failures by running them directly with full output.
"""
import subprocess
import sys
import os

def run_test_direct(script_name):
    """Run a test script with full output"""
    print(f"\n{'='*80}")
    print(f"Running: {script_name}")
    print('='*80)
    
    try:
        # Run with full output
        result = subprocess.run(
            [sys.executable, script_name],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            capture_output=False,  # Don't capture - show all output
            timeout=30
        )
        
        print(f"\nReturn code: {result.returncode}")
        return result.returncode == 0
        
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    """Debug the failing tests"""
    print("Debugging Hylomorphic Optics Test Failures")
    print("=" * 80)
    
    # Run the unit tests directly
    print("\n1. Running unit tests directly...")
    test_result = run_test_direct("test_digital_optics.py")
    
    if not test_result:
        print("\n" + "="*80)
        print("UNIT TEST DEBUGGING")
        print("="*80)
        
        # Try to import and run specific tests
        try:
            import unittest
            import test_digital_optics
            
            # Create test suite
            loader = unittest.TestLoader()
            suite = loader.loadTestsFromModule(test_digital_optics)
            
            # Run with verbosity
            runner = unittest.TextTestRunner(verbosity=2)
            print("\nRunning tests with verbosity...")
            result = runner.run(suite)
            
            print(f"\nTests run: {result.testsRun}")
            if result.failures:
                print(f"Failures: {len(result.failures)}")
                for test, traceback in result.failures[:3]:  # Show first 3
                    print(f"\nFailed test: {test}")
                    print(f"Error: {traceback}")
            if result.errors:
                print(f"Errors: {len(result.errors)}")
                for test, traceback in result.errors[:3]:  # Show first 3
                    print(f"\nError in test: {test}")
                    print(f"Error: {traceback}")
                    
        except Exception as e:
            print(f"Could not run tests directly: {e}")
    
    print("\n" + "="*80)
    print("2. Running interface comparison example...")
    example_result = run_test_direct("examples/interface_comparison.py")
    
    if not example_result:
        print("\n" + "="*80)
        print("INTERFACE COMPARISON DEBUGGING")
        print("="*80)
        
        # Try to import and run main directly
        try:
            import examples.interface_comparison as ic
            
            print("\nTrying to run main() function directly...")
            result = ic.main()
            print(f"Main function returned: {result}")
            
        except ImportError as e:
            print(f"Import error: {e}")
            print("\nTrying alternative import...")
            try:
                sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                import interface_comparison as ic2
                print("Successfully imported interface_comparison")
            except Exception as e2:
                print(f"Alternative import also failed: {e2}")
        except Exception as e:
            print(f"Error running interface_comparison: {e}")
    
    print("\n" + "="*80)
    print("DEBUGGING SUMMARY")
    print("="*80)
    
    if test_result and example_result:
        print("✅ Both tests passed when run directly!")
        print("\nThe issue may be with the test runner's output capture.")
    else:
        print("⚠️ Tests still failing when run directly.")
        print("\nNext steps:")
        print("1. Check for Python version compatibility")
        print("2. Check for missing imports in test files")
        print("3. Run individual test classes separately")
    
    # Suggest running the simple structure tests
    print("\n" + "="*80)
    print("RECOMMENDATION")
    print("="*80)
    print("Run the structure tests first to verify everything is set up correctly:")
    print("  python run_simple_tests.py")
    print("\nThis will validate the project structure without running the failing tests.")

if __name__ == "__main__":
    main()