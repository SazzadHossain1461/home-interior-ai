"""
Setup verification script - checks if all dependencies and configurations are ready.
"""
import sys
import os

def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} (need 3.10+)")
        return False

def check_backend_deps():
    """Check backend dependencies"""
    print("\nChecking backend dependencies...")
    required = [
        "fastapi",
        "uvicorn",
        "sqlalchemy",
        "pydantic",
        "python-jose",
        "passlib",
    ]
    
    missing = []
    for dep in required:
        try:
            __import__(dep.replace("-", "_"))
            print(f"  ✓ {dep}")
        except ImportError:
            print(f"  ✗ {dep} (missing)")
            missing.append(dep)
    
    # Check ML dependencies (optional)
    print("\nChecking ML dependencies (optional)...")
    ml_deps = ["torch", "diffusers", "transformers", "datasets"]
    ml_missing = []
    for dep in ml_deps:
        try:
            __import__(dep)
            print(f"  ✓ {dep}")
        except ImportError:
            print(f"  ✗ {dep} (missing - needed for AI stylization)")
            ml_missing.append(dep)
    
    if ml_missing:
        print(f"\n  Install with: pip install {' '.join(ml_missing)}")
    
    return len(missing) == 0

def check_database_config():
    """Check database configuration"""
    print("\nChecking database configuration...")
    try:
        from app.core.config import settings
        if settings.POSTGRES_USER and settings.POSTGRES_DB:
            print(f"  ✓ Database config found (DB: {settings.POSTGRES_DB})")
            return True
        else:
            print("  ✗ Database config incomplete")
            return False
    except Exception as e:
        print(f"  ✗ Config error: {e}")
        return False

def check_directories():
    """Check required directories exist"""
    print("\nChecking directories...")
    dirs = [
        "backend/app",
        "backend/app/api/v1",
        "frontend/app",
        "uploads"
    ]
    
    all_exist = True
    for d in dirs:
        if os.path.exists(d):
            print(f"  ✓ {d}/")
        else:
            print(f"  ✗ {d}/ (missing)")
            if d == "uploads":
                print("    (will be created automatically)")
            all_exist = False
    
    return all_exist

def check_env_file():
    """Check .env file exists"""
    print("\nChecking environment file...")
    if os.path.exists(".env"):
        print("  ✓ .env file exists")
        return True
    else:
        print("  ✗ .env file missing (create from .env.example)")
        return False

def main():
    """Run all checks"""
    print("=" * 50)
    print("Home Interior AI - Setup Verification")
    print("=" * 50)
    
    results = []
    
    results.append(("Python version", check_python_version()))
    results.append(("Backend dependencies", check_backend_deps()))
    results.append(("Database config", check_database_config()))
    results.append(("Directories", check_directories()))
    results.append(("Environment file", check_env_file()))
    
    print("\n" + "=" * 50)
    print("Summary:")
    print("=" * 50)
    
    all_pass = True
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{name}: {status}")
        if not passed:
            all_pass = False
    
    print("\n" + "=" * 50)
    if all_pass:
        print("✓ All checks passed! Ready to run.")
    else:
        print("✗ Some checks failed. Fix issues above before running.")
    print("=" * 50)
    
    return 0 if all_pass else 1

if __name__ == "__main__":
    # Add backend to path
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
    sys.exit(main())
