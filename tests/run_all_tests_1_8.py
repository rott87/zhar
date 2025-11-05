#!/usr/bin/env python3
"""
ЖАР 1.8 Test Suite Runner
Comprehensive test suite for all ЖАР 1.8 professional features
"""

import pytest
import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def main():
    """Run the complete ЖАР 1.8 test suite"""
    
    print("🎯 ЖАР 1.8 Professional Version - Test Suite")
    print("=" * 50)
    
    # Test files to run
    test_files = [
        "tests/test_version_1_8.py",           # Main 1.8 features
        "tests/test_errors_1_8.py",           # Error handling system  
        "tests/test_modules_1_8.py",          # Module system
        "tests/test_performance_1_8.py",      # Performance & optimization
        "tests/test_stdlib_1_8.py",           # Standard library
    ]
    
    # Check which test files exist
    existing_tests = []
    missing_tests = []
    
    for test_file in test_files:
        if Path(test_file).exists():
            existing_tests.append(test_file)
        else:
            missing_tests.append(test_file)
    
    if missing_tests:
        print(f"⚠️  Missing test files: {missing_tests}")
    
    if not existing_tests:
        print("❌ No test files found!")
        return 1
    
    print(f"✅ Found {len(existing_tests)} test files")
    print()
    
    # Run tests with different configurations
    test_configurations = [
        {
            'name': '🔍 Quick Smoke Tests',
            'args': ['-v', '-x', '--tb=short', '-k', 'not performance and not benchmark']
        },
        {
            'name': '⚡ Performance Tests', 
            'args': ['-v', '-s', '--tb=short', '-k', 'performance or benchmark']
        },
        {
            'name': '🧪 Full Test Suite',
            'args': ['-v', '--tb=short', '--maxfail=5']
        },
    ]
    
    results = {}
    
    for config in test_configurations:
        print(f"\n{config['name']}")
        print("-" * 40)
        
        # Build pytest arguments
        pytest_args = existing_tests + config['args']
        
        try:
            # Run tests
            exit_code = pytest.main(pytest_args)
            results[config['name']] = 'PASSED' if exit_code == 0 else 'FAILED'
            
        except Exception as e:
            print(f"Error running {config['name']}: {e}")
            results[config['name']] = 'ERROR'
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 50)
    
    for name, result in results.items():
        status_emoji = "✅" if result == "PASSED" else ("❌" if result == "FAILED" else "⚠️")
        print(f"{status_emoji} {name}: {result}")
    
    # Overall assessment
    passed_count = sum(1 for result in results.values() if result == "PASSED")
    total_count = len(results)
    
    print(f"\n🎯 Overall: {passed_count}/{total_count} test suites passed")
    
    if passed_count == total_count:
        print("🎉 ЖАР 1.8 - All systems operational!")
        return 0
    else:
        print("🔧 Some issues found - check logs above")
        return 1


def run_coverage_analysis():
    """Run test coverage analysis"""
    
    print("\n📈 Test Coverage Analysis")
    print("-" * 30)
    
    try:
        # Try to run with coverage if available
        import coverage
        
        cov = coverage.Coverage()
        cov.start()
        
        # Run main tests
        exit_code = pytest.main([
            'tests/test_version_1_8.py',
            'tests/test_errors_1_8.py', 
            'tests/test_modules_1_8.py',
            '-v', '--tb=short'
        ])
        
        cov.stop()
        cov.save()
        
        print("Coverage report:")
        cov.report(show_missing=True)
        
    except ImportError:
        print("Coverage package not available - install with: pip install coverage")
    except Exception as e:
        print(f"Coverage analysis failed: {e}")


def validate_1_8_upgrade():
    """Validate that ЖАР 1.8 upgrade is complete"""
    
    print("\n🔍 Validating ЖАР 1.8 Upgrade")
    print("-" * 35)
    
    validation_checks = [
        # Version check
        {
            'name': 'Version updated to 1.8',
            'check': lambda: Path('pyproject.toml').exists() and '1.8' in Path('pyproject.toml').read_text(),
            'required': True
        },
        
        # Core components
        {
            'name': 'Error handling system',
            'check': lambda: Path('core/exceptions.py').exists(),
            'required': True
        },
        {
            'name': 'Module system',  
            'check': lambda: Path('core/modules.py').exists(),
            'required': True
        },
        {
            'name': 'VM optimizations',
            'check': lambda: Path('core/optimizer.py').exists(),
            'required': True
        },
        {
            'name': 'Debug & profiling',
            'check': lambda: Path('core/debugger.py').exists(),
            'required': True
        },
        
        # Standard library
        {
            'name': 'Standard library directory',
            'check': lambda: Path('std').exists() and Path('std').is_dir(),
            'required': True
        },
        {
            'name': 'Mathematics module',
            'check': lambda: Path('std/математика.zhar').exists(),
            'required': False
        },
        {
            'name': 'String utilities module',
            'check': lambda: Path('std/низове.zhar').exists(),
            'required': False
        },
        {
            'name': 'Data structures module',
            'check': lambda: Path('std/структури.zhar').exists(),
            'required': False
        },
        {
            'name': 'Testing framework module',
            'check': lambda: Path('std/тестове.zhar').exists(),
            'required': False
        },
        
        # Examples and demos
        {
            'name': 'Examples directory',
            'check': lambda: Path('examples').exists() and Path('examples').is_dir(),
            'required': False
        },
        {
            'name': 'Main 1.8 demo',
            'check': lambda: Path('examples/demo_1_8.zhar').exists(),
            'required': False
        },
        
        # Documentation
        {
            'name': 'ЖАР 1.8 README',
            'check': lambda: Path('README_1_8.md').exists(),
            'required': False
        },
    ]
    
    passed_checks = 0
    failed_checks = 0
    missing_optional = 0
    
    for check in validation_checks:
        try:
            result = check['check']()
            if result:
                print(f"✅ {check['name']}")
                passed_checks += 1
            else:
                if check['required']:
                    print(f"❌ {check['name']} (REQUIRED)")
                    failed_checks += 1
                else:
                    print(f"⚠️  {check['name']} (optional)")
                    missing_optional += 1
        except Exception as e:
            if check['required']:
                print(f"❌ {check['name']}: {e}")
                failed_checks += 1
            else:
                print(f"⚠️  {check['name']}: {e}")
                missing_optional += 1
    
    print(f"\n📊 Validation Summary:")
    print(f"   ✅ Passed: {passed_checks}")
    print(f"   ❌ Failed: {failed_checks}")  
    print(f"   ⚠️  Missing optional: {missing_optional}")
    
    if failed_checks == 0:
        print(f"\n🎉 ЖАР 1.8 upgrade validation PASSED!")
        print(f"   Professional version is ready for use.")
        return True
    else:
        print(f"\n🔧 ЖАР 1.8 upgrade validation FAILED!")
        print(f"   {failed_checks} required components missing.")
        return False


if __name__ == "__main__":
    print("🚀 Starting ЖАР 1.8 Professional Test Suite")
    print()
    
    # First validate the upgrade
    upgrade_valid = validate_1_8_upgrade()
    
    if not upgrade_valid:
        print("\n❌ Cannot run tests - upgrade validation failed")
        sys.exit(1)
    
    # Run the main test suite
    exit_code = main()
    
    # Optionally run coverage analysis
    if '--coverage' in sys.argv:
        run_coverage_analysis()
    
    sys.exit(exit_code)