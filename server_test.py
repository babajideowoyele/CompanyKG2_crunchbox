#!/usr/bin/env python
"""
Server validation script - Run this before heavy computation.

Tests:
1. Dependencies are installed
2. GPU is available (if expected)
3. Data directory is writable
4. Input validation works
5. Constants are loaded correctly
"""

import sys
import os
import torch


def test_imports():
    """Test that all required packages are installed."""
    print("=" * 70)
    print("TEST 1: Checking imports...")
    print("=" * 70)

    try:
        import numpy as np
        import pandas as pd
        import scipy
        import sklearn
        print("✓ Core dependencies: numpy, pandas, scipy, sklearn")

        import torch
        print(f"✓ PyTorch version: {torch.__version__}")

        from companykg.kg import CompanyKG
        from companykg.settings import AVAILABLE_FEATURE_TYPES
        print("✓ CompanyKG imports successful")

        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False


def test_gpu():
    """Check GPU availability."""
    print("\n" + "=" * 70)
    print("TEST 2: Checking GPU availability...")
    print("=" * 70)

    cuda_available = torch.cuda.is_available()

    if cuda_available:
        gpu_count = torch.cuda.device_count()
        gpu_name = torch.cuda.get_device_name(0)
        print(f"✓ CUDA available: {cuda_available}")
        print(f"✓ GPU count: {gpu_count}")
        print(f"✓ GPU name: {gpu_name}")
        print(f"✓ CUDA version: {torch.version.cuda}")
    else:
        print("⚠ CUDA not available - will use CPU (slower but OK)")

    return True


def test_data_directory():
    """Test data directory creation and write permissions."""
    print("\n" + "=" * 70)
    print("TEST 3: Checking data directory...")
    print("=" * 70)

    data_dir = "./data"

    try:
        os.makedirs(data_dir, exist_ok=True)
        print(f"✓ Data directory exists/created: {os.path.abspath(data_dir)}")

        # Test write permission
        test_file = os.path.join(data_dir, ".test_write")
        with open(test_file, 'w') as f:
            f.write("test")
        os.remove(test_file)
        print(f"✓ Data directory is writable")

        return True
    except Exception as e:
        print(f"✗ Data directory error: {e}")
        return False


def test_validation():
    """Test input validation feature."""
    print("\n" + "=" * 70)
    print("TEST 4: Testing input validation...")
    print("=" * 70)

    from companykg.kg import CompanyKG
    from companykg.settings import AVAILABLE_FEATURE_TYPES

    print(f"Available feature types: {AVAILABLE_FEATURE_TYPES}")

    # Test invalid type raises error
    try:
        kg = CompanyKG(nodes_feature_type="invalid_type")
        print("✗ Validation failed - should have raised ValueError")
        return False
    except ValueError as e:
        print(f"✓ Validation works - caught invalid input")
        print(f"  Error message: {str(e)[:80]}...")
        return True


def test_config():
    """Test configuration loading."""
    print("\n" + "=" * 70)
    print("TEST 5: Testing configuration...")
    print("=" * 70)

    try:
        # Check if config module exists
        import os.path
        config_file = "config/hyperparameters.yaml"

        if os.path.exists(config_file):
            from config import load_config, get_ep_config

            config = load_config()
            ep_config = get_ep_config()

            print(f"✓ Config loaded successfully")
            print(f"  Batch size: {ep_config['batch_size']}")
            print(f"  Learning rate: {ep_config['learning_rate']}")
            return True
        else:
            print(f"⚠ Config file not found (optional): {config_file}")
            return True

    except Exception as e:
        print(f"⚠ Config loading failed (optional): {e}")
        return True


def test_memory():
    """Check available memory."""
    print("\n" + "=" * 70)
    print("TEST 6: Checking system resources...")
    print("=" * 70)

    try:
        import psutil

        mem = psutil.virtual_memory()
        print(f"✓ Total RAM: {mem.total / (1024**3):.1f} GB")
        print(f"✓ Available RAM: {mem.available / (1024**3):.1f} GB")

        if mem.available < 8 * (1024**3):
            print("⚠ Warning: Less than 8 GB RAM available")
            print("  Consider using smaller batch sizes or Metis partitioning")
    except ImportError:
        print("⚠ psutil not installed - skipping memory check")
        print("  Install with: pip install psutil")

    return True


def main():
    """Run all tests."""
    print("\n" + "*" * 70)
    print("*" + "  CompanyKG Server Validation Tests".center(68) + "*")
    print("*" * 70 + "\n")

    tests = [
        ("Imports", test_imports),
        ("GPU", test_gpu),
        ("Data Directory", test_data_directory),
        ("Input Validation", test_validation),
        ("Configuration", test_config),
        ("System Resources", test_memory),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ Test '{name}' crashed: {e}")
            results.append((name, False))

    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")

    all_passed = all(r for _, r in results)

    if all_passed:
        print("\n✓ All tests passed! Server is ready for CompanyKG.")
    else:
        print("\n⚠ Some tests failed. Please fix issues before proceeding.")
        sys.exit(1)


if __name__ == "__main__":
    main()
