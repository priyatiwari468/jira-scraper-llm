#!/usr/bin/env python3
"""
Verification script to check project completeness.
Run this before submitting to ensure everything is in place.
"""

import os
from pathlib import Path
import sys


def check_file_exists(filepath: str, description: str) -> bool:
    """Check if a file exists."""
    if Path(filepath).exists():
        print(f"✅ {description}")
        return True
    else:
        print(f"❌ MISSING: {description} ({filepath})")
        return False


def check_directory_exists(dirpath: str, description: str) -> bool:
    """Check if a directory exists."""
    if Path(dirpath).is_dir():
        print(f"✅ {description}")
        return True
    else:
        print(f"❌ MISSING: {description} ({dirpath})")
        return False


def main():
    """Run verification checks."""
    print("=" * 80)
    print("PROJECT COMPLETENESS VERIFICATION")
    print("=" * 80)
    print()
    
    all_checks = []
    
    # Core source files
    print("Checking Core Source Files...")
    all_checks.append(check_file_exists("src/__init__.py", "Package init file"))
    all_checks.append(check_file_exists("src/config.py", "Configuration module"))
    all_checks.append(check_file_exists("src/scraper.py", "Scraper module"))
    all_checks.append(check_file_exists("src/state_manager.py", "State manager module"))
    all_checks.append(check_file_exists("src/transformer.py", "Transformer module"))
    all_checks.append(check_file_exists("src/main.py", "Main CLI module"))
    print()
    
    # Utility files
    print("Checking Utility Files...")
    all_checks.append(check_file_exists("src/utils/__init__.py", "Utils init file"))
    all_checks.append(check_file_exists("src/utils/decorators.py", "Decorators utilities"))
    all_checks.append(check_file_exists("src/utils/helpers.py", "Helper utilities"))
    print()
    
    # Examples
    print("Checking Example Files...")
    all_checks.append(check_file_exists("examples/basic_usage.py", "Basic usage example"))
    all_checks.append(check_file_exists("examples/analyze_data.py", "Data analysis example"))
    all_checks.append(check_file_exists("examples/custom_filters.py", "Custom filters example"))
    all_checks.append(check_file_exists("examples/README.md", "Examples documentation"))
    print()
    
    # Documentation
    print("Checking Documentation...")
    all_checks.append(check_file_exists("README.md", "Main README"))
    all_checks.append(check_file_exists("QUICK_START.md", "Quick start guide"))
    all_checks.append(check_file_exists("PROJECT_SUMMARY.md", "Project summary"))
    all_checks.append(check_file_exists("GITHUB_UPLOAD_GUIDE.md", "GitHub upload guide"))
    all_checks.append(check_file_exists("DEVELOPMENT.md", "Development guide"))
    all_checks.append(check_file_exists("CHANGELOG.md", "Changelog"))
    print()
    
    # Configuration files
    print("Checking Configuration Files...")
    all_checks.append(check_file_exists("requirements.txt", "Requirements file"))
    all_checks.append(check_file_exists("requirements-dev.txt", "Dev requirements file"))
    all_checks.append(check_file_exists("setup.py", "Setup file"))
    all_checks.append(check_file_exists(".gitignore", "Git ignore file"))
    all_checks.append(check_file_exists("LICENSE", "License file"))
    print()
    
    # Scripts
    print("Checking Scripts...")
    all_checks.append(check_file_exists("quickstart.sh", "Quick start script"))
    print()
    
    # Directories
    print("Checking Directory Structure...")
    all_checks.append(check_directory_exists("src", "Source directory"))
    all_checks.append(check_directory_exists("examples", "Examples directory"))
    all_checks.append(check_directory_exists("data", "Data directory"))
    all_checks.append(check_directory_exists("data/raw", "Raw data directory"))
    all_checks.append(check_directory_exists("data/processed", "Processed data directory"))
    all_checks.append(check_directory_exists("data/state", "State directory"))
    all_checks.append(check_directory_exists("logs", "Logs directory"))
    print()
    
    # Summary
    print("=" * 80)
    print("VERIFICATION SUMMARY")
    print("=" * 80)
    
    total_checks = len(all_checks)
    passed_checks = sum(all_checks)
    
    print(f"Total checks: {total_checks}")
    print(f"Passed: {passed_checks}")
    print(f"Failed: {total_checks - passed_checks}")
    print()
    
    if all(all_checks):
        print("🎉 ALL CHECKS PASSED! Project is complete and ready for submission.")
        print()
        print("Next steps:")
        print("1. Review GITHUB_UPLOAD_GUIDE.md")
        print("2. Upload to GitHub")
        print("3. Share with reviewers: Naman-Bhalla and raun")
        return 0
    else:
        print("⚠️  Some checks failed. Please review the missing items above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
