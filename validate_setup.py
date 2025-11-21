"""
Validation Script - Test Bill Parser Setup
Run this to verify all components are properly installed and configured
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    print("✓ Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"  ❌ Python {version.major}.{version.minor} - Need 3.8 or higher")
        return False

def check_dependencies():
    """Check if all required packages are installed"""
    print("\n✓ Checking dependencies...")
    
    required_packages = {
        'streamlit': 'streamlit',
        'google.generativeai': 'google-generativeai',
        'openpyxl': 'openpyxl',
        'PIL': 'Pillow',
        'dotenv': 'python-dotenv',
        'requests': 'requests'
    }
    
    all_installed = True
    
    for import_name, package_name in required_packages.items():
        try:
            __import__(import_name)
            print(f"  ✅ {package_name} - Installed")
        except ImportError:
            print(f"  ❌ {package_name} - NOT installed")
            print(f"     → Run: pip install {package_name}")
            all_installed = False
    
    return all_installed

def check_project_structure():
    """Check if all project files and directories exist"""
    print("\n✓ Checking project structure...")
    
    required_files = [
        'app.py',
        'requirements.txt',
        '.env.example',
        '.gitignore',
        'README.md',
        'QUICKSTART.md',
        'CONFIG.md',
        'SETUP_SUMMARY.md'
    ]
    
    required_dirs = [
        'utils',
        'uploads',
        'output'
    ]
    
    required_utils = [
        'utils/__init__.py',
        'utils/gemini_service.py',
        'utils/excel_generator.py'
    ]
    
    all_exist = True
    
    # Check files
    for file in required_files:
        if Path(file).exists():
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file} - MISSING")
            all_exist = False
    
    # Check directories
    for dir_name in required_dirs:
        if Path(dir_name).exists():
            print(f"  ✅ {dir_name}/")
        else:
            print(f"  ❌ {dir_name}/ - MISSING")
            all_exist = False
    
    # Check utils files
    for util_file in required_utils:
        if Path(util_file).exists():
            print(f"  ✅ {util_file}")
        else:
            print(f"  ❌ {util_file} - MISSING")
            all_exist = False
    
    return all_exist

def check_env_file():
    """Check if .env file exists and has API key"""
    print("\n✓ Checking environment configuration...")
    
    env_path = Path('.env')
    env_example_path = Path('.env.example')
    
    if env_path.exists():
        print("  ✅ .env file exists")
        
        with open(env_path, 'r') as f:
            content = f.read()
            if 'GOOGLE_API_KEY' in content:
                if 'your_google_gemini_api_key_here' not in content:
                    print("  ✅ GOOGLE_API_KEY is set")
                    return True
                else:
                    print("  ⚠️  GOOGLE_API_KEY not configured (using placeholder)")
                    print("     → Edit .env and add your actual API key")
                    return False
            else:
                print("  ❌ GOOGLE_API_KEY not found in .env")
                return False
    else:
        print("  ⚠️  .env file not found")
        if env_example_path.exists():
            print("     → Run: copy .env.example .env")
            print("     → Then edit .env and add your GOOGLE_API_KEY")
        return False

def check_api_key_format():
    """Validate API key format if it exists"""
    print("\n✓ Validating API key format...")
    
    env_path = Path('.env')
    if not env_path.exists():
        print("  ⚠️  .env file not found - skipping validation")
        return False
    
    try:
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('GOOGLE_API_KEY'):
                    key_value = line.split('=', 1)[1].strip()
                    
                    if not key_value or key_value == 'your_google_gemini_api_key_here':
                        print("  ⚠️  API key is empty or placeholder")
                        return False
                    
                    if len(key_value) < 20:
                        print("  ❌ API key seems too short (expected 20+ characters)")
                        return False
                    
                    print(f"  ✅ API key format looks valid (length: {len(key_value)})")
                    return True
        
        print("  ⚠️  GOOGLE_API_KEY not found in .env")
        return False
        
    except Exception as e:
        print(f"  ❌ Error reading .env file: {str(e)}")
        return False

def test_imports():
    """Test if core modules can be imported"""
    print("\n✓ Testing module imports...")
    
    try:
        from utils.gemini_service import GeminiService
        print("  ✅ gemini_service.py can be imported")
    except ImportError as e:
        print(f"  ❌ Failed to import gemini_service: {str(e)}")
        return False
    
    try:
        from utils.excel_generator import ExcelGenerator
        print("  ✅ excel_generator.py can be imported")
    except ImportError as e:
        print(f"  ❌ Failed to import excel_generator: {str(e)}")
        return False
    
    try:
        import streamlit as st
        print("  ✅ streamlit can be imported")
    except ImportError as e:
        print(f"  ❌ Failed to import streamlit: {str(e)}")
        return False
    
    return True

def print_summary(checks):
    """Print validation summary"""
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)
    
    passed = sum(1 for check in checks.values() if check)
    total = len(checks)
    
    for check_name, result in checks.items():
        status = "✅ PASS" if result else "⚠️  INCOMPLETE"
        print(f"{status} - {check_name}")
    
    print(f"\nResult: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 All checks passed! Ready to run:")
        print("   streamlit run app.py")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
    
    print("="*60)

def main():
    """Run all validation checks"""
    print("\n" + "="*60)
    print("BILL PARSER - SETUP VALIDATION")
    print("="*60)
    
    checks = {
        "Python Version": check_python_version(),
        "Dependencies": check_dependencies(),
        "Project Structure": check_project_structure(),
        "Environment Config": check_env_file(),
        "API Key Format": check_api_key_format(),
        "Module Imports": test_imports()
    }
    
    print_summary(checks)
    
    return 0 if all(checks.values()) else 1

if __name__ == "__main__":
    sys.exit(main())
