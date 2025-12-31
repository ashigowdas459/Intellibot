#!/usr/bin/env python3
"""
Master Test Execution Script
Runs all test scenarios and generates comprehensive report
"""

import subprocess
import sys
import os
from pathlib import Path


def check_dependencies():
    """Check if required packages are installed."""
    print("\n" + "="*60)
    print("Checking Dependencies")
    print("="*60 + "\n")
    
    try:
        import reportlab
        print("✅ reportlab is installed")
        return True
    except ImportError:
        print("❌ reportlab is NOT installed!")
        print("\nTo install required packages, run:")
        print("  pip install reportlab")
        print("\nOr use the setup script:")
        print("  setup.bat")
        return False


def run_command(command, description):
    """Run a command and report results."""
    print(f"\n{'='*60}")
    print(f"{description}")
    print(f"{'='*60}\n")
    
    try:
        result = subprocess.run(command, shell=True, cwd=str(Path(__file__).parent))
        
        if result.returncode == 0:
            print(f"\n✅ {description} - SUCCESS")
            return True
        else:
            print(f"\n❌ {description} - FAILED (code {result.returncode})")
            return False
    except Exception as e:
        print(f"\n❌ {description} - ERROR: {str(e)}")
        return False


def main():
    print("""
╔════════════════════════════════════════════════════════════╗
║  IntelligentOCR_Engine - Complete Test Suite             ║
║                                                            ║
║  This script will:                                         ║
║  1. Verify Python dependencies                             ║
║  2. Generate test PDF files                                ║
║  3. Run all 10 test scenarios                              ║
║  4. Generate HTML report                                   ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    # Step 0: Check dependencies
    if not check_dependencies():
        return 1
    
    # Step 1: Generate PDFs
    if not run_command(
        f"{sys.executable} tests/generate_pdfs.py",
        "Step 1: Generating Test PDF Files"
    ):
        print("\n⚠️  PDF generation failed, but continuing with tests...")
    
    # Step 2: Run tests
    if not run_command(
        f"{sys.executable} tests/test_runner.py",
        "Step 2: Running Test Suite (10 Scenarios)"
    ):
        print("\n❌ Test execution failed!")
        return 1
    
    # Step 3: Generate HTML report
    if not run_command(
        f"{sys.executable} tests/generate_report.py",
        "Step 3: Generating HTML Test Report"
    ):
        print("\n⚠️  Report generation had issues")
    
    # Final summary
    print(f"\n{'='*60}")
    print("Test Suite Completion Summary")
    print(f"{'='*60}")
    print(f"\n📊 Results saved to:")
    print(f"   ✓ JSON: tests/TEST_SUMMARY.json")
    print(f"   ✓ HTML: tests/TEST_REPORT.html")
    print(f"\n📂 Next steps:")
    print(f"   1. Open tests/TEST_REPORT.html in your browser")
    print(f"   2. Review test results and coverage")
    print(f"   3. Check individual scenario folders for details")
    print(f"\n✅ All tasks completed successfully!")
    print(f"{'='*60}\n")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())