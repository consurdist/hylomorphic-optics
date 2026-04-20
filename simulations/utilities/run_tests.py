#!/usr/bin/env python3
"""
Consolidated test runner for LCARS analysis and simulation tools.
Combines functionality from:
- run_all_examples.py (example execution)
- run_simple_tests.py (basic tests)
- run_tests_properly.py (comprehensive testing)

Features:
- Unified test execution framework
- Comprehensive test discovery and execution
- Detailed reporting and statistics
- Support for different test types (unit, integration, example)
"""
import sys
import os
import time
import json
import subprocess
import importlib.util
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime
from dataclasses import dataclass, asdict

@dataclass
class TestResult:
    """Test execution result"""
    test_name: str
    test_type: str  # 'unit', 'integration', 'example'
    status: str  # 'passed', 'failed', 'skipped', 'error'
    execution_time: float
    message: Optional[str] = None
    details: Optional[Dict] = None

class TestRunner:
    """Consolidated test runner for LCARS analysis tools"""
    
    def __init__(self, tests_dir: Path = None, output_dir: Path = None):
        self.tests_dir = tests_dir or Path(__file__).parent.parent / "tests"
        self.output_dir = output_dir or Path(__file__).parent.parent / "output" / "test_results"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Test discovery patterns
        self.test_patterns = {
            'unit': ['test_*.py', '*_test.py'],
            'example': ['example_*.py', 'demonstrate_*.py'],
            'integration': ['integration_*.py']
        }
        
        # Test categories and their descriptions
        self.test_categories = {
            'unit': 'Unit tests for individual functions and modules',
            'integration': 'Integration tests for system components',
            'example': 'Example demonstrations and usage scenarios'
        }
    
    def discover_tests(self) -> Dict[str, List[Path]]:
        """Discover tests in the tests directory"""
        discovered_tests = {category: [] for category in self.test_patterns}
        
        if not self.tests_dir.exists():
            print(f"⚠️ Tests directory not found: {self.tests_dir}")
            return discovered_tests
        
        # Scan for test files
        for category, patterns in self.test_patterns.items():
            for pattern in patterns:
                for test_file in self.tests_dir.glob(pattern):
                    if test_file not in discovered_tests[category]:
                        discovered_tests[category].append(test_file)
        
        # Also look for tests in examples directory
        examples_dir = self.tests_dir.parent / "examples"
        if examples_dir.exists():
            for example_file in examples_dir.glob("*.py"):
                if example_file not in discovered_tests['example']:
                    discovered_tests['example'].append(example_file)
        
        return discovered_tests
    
    def run_python_test(self, test_file: Path, test_type: str) -> TestResult:
        """Run a single Python test file"""
        test_name = test_file.stem
        start_time = time.time()
        
        print(f"  🧪 Running {test_type} test: {test_name}")
        
        try:
            # Run the test script
            result = subprocess.run(
                [sys.executable, str(test_file)],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            execution_time = time.time() - start_time
            
            # Determine test status
            if result.returncode == 0:
                status = 'passed'
                message = f"Test completed successfully"
            else:
                status = 'failed'
                message = f"Test failed with exit code {result.returncode}"
                
                if result.stderr:
                    message += f"\nStderr: {result.stderr[:500]}"
            
            # Extract details from output
            details = {
                'return_code': result.returncode,
                'stdout_length': len(result.stdout),
                'stderr_length': len(result.stderr),
                'execution_time': execution_time
            }
            
            if result.stdout:
                # Try to extract summary from stdout
                lines = result.stdout.strip().split('\n')
                if lines:
                    details['last_output_line'] = lines[-1][:200]
            
            return TestResult(
                test_name=test_name,
                test_type=test_type,
                status=status,
                execution_time=execution_time,
                message=message,
                details=details
            )
            
        except subprocess.TimeoutExpired:
            execution_time = time.time() - start_time
            return TestResult(
                test_name=test_name,
                test_type=test_type,
                status='error',
                execution_time=execution_time,
                message=f"Test timed out after {execution_time:.1f}s",
                details={'timeout': True}
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            return TestResult(
                test_name=test_name,
                test_type=test_type,
                status='error',
                execution_time=execution_time,
                message=f"Error executing test: {e}",
                details={'exception': str(e)}
            )
    
    def run_all_tests(self, categories: List[str] = None) -> Dict[str, Any]:
        """Run all discovered tests"""
        print("=" * 80)
        print("LCARS ANALYSIS TOOLS - TEST SUITE EXECUTION")
        print(f"Tests directory: {self.tests_dir}")
        print(f"Output directory: {self.output_dir}")
        print("=" * 80)
        
        if categories is None:
            categories = list(self.test_categories.keys())
        
        # Discover tests
        all_tests = self.discover_tests()
        
        # Print test discovery summary
        print("\n📊 TEST DISCOVERY SUMMARY:")
        total_tests = 0
        for category in categories:
            test_count = len(all_tests.get(category, []))
            total_tests += test_count
            print(f"  {category:12s}: {test_count:3d} tests - {self.test_categories.get(category, '')}")
        
        if total_tests == 0:
            print("\n❌ No tests found to execute")
            return {}
        
        print(f"\n🚀 Executing {total_tests} tests...")
        
        # Run tests
        all_results = {category: [] for category in categories}
        start_time = time.time()
        
        for category in categories:
            test_files = all_tests.get(category, [])
            if not test_files:
                continue
            
            print(f"\n📁 {category.upper()} TESTS ({len(test_files)}):")
            print("-" * 60)
            
            for test_file in test_files:
                result = self.run_python_test(test_file, category)
                all_results[category].append(result)
                
                # Display immediate result
                status_emoji = {
                    'passed': '✅',
                    'failed': '❌',
                    'error': '⚠️',
                    'skipped': '⏭️'
                }.get(result.status, '❓')
                
                print(f"  {status_emoji} {result.test_name:30s} {result.execution_time:6.2f}s - {result.message}")
        
        total_time = time.time() - start_time
        
        # Generate summary statistics
        summary = self.generate_summary(all_results, total_time)
        
        # Save results
        output_files = self.save_results(all_results, summary)
        
        # Print final summary
        self.print_summary(summary)
        
        return {
            'results': {k: [asdict(r) for r in v] for k, v in all_results.items()},
            'summary': summary,
            'output_files': output_files
        }
    
    def generate_summary(self, all_results: Dict[str, List[TestResult]], total_time: float) -> Dict:
        """Generate summary statistics from test results"""
        summary = {
            'total_tests': 0,
            'passed': 0,
            'failed': 0,
            'errors': 0,
            'skipped': 0,
            'by_category': {},
            'total_execution_time': total_time,
            'timestamp': datetime.now().isoformat()
        }
        
        for category, results in all_results.items():
            category_summary = {
                'total': len(results),
                'passed': 0,
                'failed': 0,
                'errors': 0,
                'skipped': 0,
                'execution_time': 0
            }
            
            for result in results:
                summary['total_tests'] += 1
                category_summary['total'] += 1
                category_summary[result.status] += 1
                category_summary['execution_time'] += result.execution_time
                
                summary[result.status] += 1
            
            summary['by_category'][category] = category_summary
        
        # Calculate percentages
        if summary['total_tests'] > 0:
            summary['pass_percentage'] = round(summary['passed'] / summary['total_tests'] * 100, 1)
            summary['fail_percentage'] = round(summary['failed'] / summary['total_tests'] * 100, 1)
            summary['error_percentage'] = round(summary['errors'] / summary['total_tests'] * 100, 1)
        
        return summary
    
    def save_results(self, all_results: Dict[str, List[TestResult]], summary: Dict) -> Dict:
        """Save test results to files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        run_dir = self.output_dir / f"test_run_{timestamp}"
        run_dir.mkdir(parents=True, exist_ok=True)
        
        output_files = {}
        
        # Save detailed JSON results
        detailed_path = run_dir / "test_results.json"
        detailed_data = {
            'metadata': {
                'timestamp': timestamp,
                'total_tests': summary['total_tests'],
                'run_date': datetime.now().isoformat()
            },
            'summary': summary,
            'results': {k: [asdict(r) for r in v] for k, v in all_results.items()}
        }
        
        with open(detailed_path, 'w') as f:
            json.dump(detailed_data, f, indent=2)
        output_files['detailed_json'] = detailed_path
        
        # Save summary report
        summary_path = run_dir / "summary.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        output_files['summary_json'] = summary_path
        
        # Save readable text report
        report_path = run_dir / "test_report.txt"
        with open(report_path, 'w') as f:
            f.write("LCARS ANALYSIS TOOLS - TEST EXECUTION REPORT\n")
            f.write("=" * 70 + "\n\n")
            f.write(f"Test execution date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total tests executed: {summary['total_tests']}\n\n")
            
            f.write("OVERALL RESULTS:\n")
            f.write("-" * 40 + "\n")
            f.write(f"Passed:        {summary.get('passed', 0):4d} ({summary.get('pass_percentage', 0):.1f}%)\n")
            f.write(f"Failed:        {summary.get('failed', 0):4d} ({summary.get('fail_percentage', 0):.1f}%)\n")
            f.write(f"Errors:        {summary.get('errors', 0):4d} ({summary.get('error_percentage', 0):.1f}%)\n")
            f.write(f"Skipped:       {summary.get('skipped', 0):4d}\n")
            f.write(f"Total time:    {summary.get('total_execution_time', 0):.1f}s\n\n")
            
            f.write("RESULTS BY CATEGORY:\n")
            f.write("-" * 40 + "\n")
            for category, cat_summary in summary.get('by_category', {}).items():
                f.write(f"\n{category.upper()}:\n")
                f.write(f"  Total:       {cat_summary.get('total', 0):4d}\n")
                f.write(f"  Passed:      {cat_summary.get('passed', 0):4d}\n")
                f.write(f"  Failed:      {cat_summary.get('failed', 0):4d}\n")
                f.write(f"  Errors:      {cat_summary.get('errors', 0):4d}\n")
                f.write(f"  Time:        {cat_summary.get('execution_time', 0):.2f}s\n")
        
        output_files['report'] = report_path
        
        print(f"\n📊 Test results saved to: {run_dir}")
        print(f"   Detailed results: {detailed_path.name}")
        print(f"   Summary report: {report_path.name}")
        
        return output_files
    
    def print_summary(self, summary: Dict):
        """Print a colorful summary of test results"""
        print("\n" + "=" * 80)
        print("TEST EXECUTION SUMMARY")
        print("=" * 80)
        
        total = summary.get('total_tests', 0)
        passed = summary.get('passed', 0)
        failed = summary.get('failed', 0)
        errors = summary.get('errors', 0)
        total_time = summary.get('total_execution_time', 0)
        
        if total == 0:
            print("❌ No tests were executed")
            return
        
        # Determine overall status
        if failed == 0 and errors == 0:
            status = "✅ ALL TESTS PASSED"
        elif failed > 0:
            status = f"❌ {failed} TEST(S) FAILED"
        else:
            status = f"⚠️  {errors} TEST(S) HAD ERRORS"
        
        print(f"\n{status}")
        print(f"   Total tests: {total}")
        print(f"   Passed:      {passed} ({summary.get('pass_percentage', 0):.1f}%)")
        print(f"   Failed:      {failed} ({summary.get('fail_percentage', 0):.1f}%)")
        print(f"   Errors:      {errors} ({summary.get('error_percentage', 0):.1f}%)")
        print(f"   Total time:  {total_time:.2f}s")
        
        # Print category breakdown
        print("\n📊 CATEGORY BREAKDOWN:")
        for category, cat_summary in summary.get('by_category', {}).items():
            cat_total = cat_summary.get('total', 0)
            if cat_total > 0:
                passed_pct = (cat_summary.get('passed', 0) / cat_total) * 100
                status_char = "✅" if cat_summary.get('failed', 0) == 0 and cat_summary.get('errors', 0) == 0 else "❌"
                print(f"   {status_char} {category:12s}: {passed_pct:5.1f}% ({cat_summary.get('passed', 0)}/{cat_total})")
        
        print("=" * 80)

def main():
    """Main execution function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Consolidated test runner for LCARS analysis tools")
    parser.add_argument("--tests-dir", help="Directory containing test files")
    parser.add_argument("--output-dir", help="Output directory for test results")
    parser.add_argument("--categories", nargs="+", 
                       choices=['unit', 'integration', 'example'],
                       help="Test categories to run (default: all)")
    parser.add_argument("--list-only", action="store_true",
                       help="Only list discovered tests, don't run them")
    
    args = parser.parse_args()
    
    runner = TestRunner(
        tests_dir=Path(args.tests_dir) if args.tests_dir else None,
        output_dir=Path(args.output_dir) if args.output_dir else None
    )
    
    if args.list_only:
        # Just list tests
        tests = runner.discover_tests()
        print("\n📋 DISCOVERED TESTS:")
        total = 0
        for category, test_files in tests.items():
            if test_files:
                print(f"\n{category.upper()} ({len(test_files)}):")
                for test_file in test_files:
                    print(f"  - {test_file.name}")
                total += len(test_files)
        print(f"\n📊 Total: {total} test files discovered")
    else:
        # Run tests
        runner.run_all_tests(categories=args.categories)

if __name__ == "__main__":
    main()