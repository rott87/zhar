#!/usr/bin/env python3
"""
Improved Rust integration test without code quality warnings
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_import():
    """Тества дали може да се импортира Rust core модула"""
    print("🦀 Тестване на Rust import...")
    
    try:
        sys.path.insert(0, str(project_root / 'rust_core'))
        # Import test
        __import__('zhar_core')
        
        print("✅ Rust import успешен!")
        return True
        
    except (ImportError, RuntimeError) as e:
        print(f"❌ Грешка при import: {e}")
        return False


def test_version():
    """Тества version функцията"""
    print("\n📋 Тестване на version...")
    
    try:
        import zhar_core
        
        version = zhar_core.version()
        print("✅ Version получена успешно")
        print(f"🦀 Rust Core Version: {version}")
        return True
        
    except (ImportError, RuntimeError) as e:
        print(f"❌ Грешка при version тест: {e}")
        return False


def test_vm_creation():
    """Тества създаването на VM"""
    print("\n🖥️ Тестване на VM създаване...")
    
    try:
        from core.rust_integration import create_rust_vm
        
        result = create_rust_vm()
        if result and "status" in result:
            print(f"✅ VM тест: {result['status']}")
            print(f"   Backend: {result.get('backend', 'unknown')}")
            print(f"   State: {result.get('state', 'unknown')}")
            return True
        else:
            print("❌ VM създаването неуспешно")
            return False
    except (ImportError, RuntimeError) as e:
        print(f"❌ Грешка при VM тест: {e}")
        return False


def test_performance_benchmark():
    """Прави performance тест"""
    print("\n⚡ Правя performance benchmark...")
    
    try:
        from core.rust_integration import benchmark_rust_performance
        
        result = benchmark_rust_performance(1000)
        
        if result and "rust_time" in result:
            print("✅ Benchmark успешен!")
            print(f"   Rust време: {result['rust_time']:.6f}s")
            print(f"   Итерации: {result.get('iterations', 0)}")
            return True
        else:
            print("❌ Benchmark неуспешен")
            return False
            
    except (ImportError, RuntimeError) as e:
        print(f"❌ Benchmark грешка: {e}")
        return False


def test_backend_direct():
    """Тества директно backend функциите"""
    print("\n🎯 Тестване на директно backend...")
    
    try:
        import zhar_core
        
        # High-performance backend
        backend_result = zhar_core.create_high_perf_backend()
        print("✅ VM създаден успешно")
        
        for key, value in backend_result.items():
            print(f"   {key}: {value}")
            
        # Директни тестове
        try:
            backend = zhar_core.ZharHighPerfBackend()
            
            # SIMD тест
            simd_result = backend.test_simd()
            print(f"   SIMD тест: {simd_result}")
            
            return True
            
        except (ImportError, RuntimeError) as e:
            print(f"❌ Директен backend тест грешка: {e}")
            return False
            
    except (ImportError, RuntimeError) as e:
        print(f"❌ Backend тест грешка: {e}")
        return False


def test_stability_manager():
    """Тества stability manager функциите"""
    print("\n🛡️ Тестване на Stability Manager...")
    
    try:
        import zhar_core
        
        # Създаване на stability manager
        stability_result = zhar_core.create_stability_manager(1024)
        
        for key, value in stability_result.items():
            print(f"   {key}: {value}")
            
        # Директни тестове
        try:
            manager = zhar_core.ZharStabilityManager(512)
            
            # Health check
            health = manager.health_check()
            print("   Health check резултати:")
            
            for check_name, passed in health.items():
                status = "✅" if passed else "❌"
                print(f"     {status} {check_name}: {passed}")
            
            return True
            
        except (ImportError, RuntimeError) as e:
            print(f"❌ Директен stability тест грешка: {e}")
            return False
            
    except (ImportError, RuntimeError) as e:
        print(f"❌ Stability manager грешка: {e}")
        return False


def main():
    """Главна функция която стартира всички тестове"""
    print("🚀 ЖАР Rust Integration - IMPROVED Tests")
    print("=" * 50)
    
    tests = [
        test_import,
        test_version, 
        test_vm_creation,
        test_performance_benchmark,
        test_backend_direct,
        test_stability_manager
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"🏁 Резултати: {passed}/{total} тестове минаха")
    
    if passed == total:
        print("🎉 Всички тестове са успешни!")
        print("✅ Rust интеграцията работи перфектно")
    else:
        print(f"⚠️ {total - passed} теста не минаха")
        print("🔧 Моля проверете настройките")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)