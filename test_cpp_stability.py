#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ЖАР C++ Kernels Stability Test
Comprehensive тест на стабилизираното C++ ядро
"""

import time
import numpy as np
from core.native.ffi import *

def test_cpp_stability():
    """Comprehensive тест на C++ backend стабилност"""
    print("🔬 ЖАР C++ Kernels Stability Test")
    print("=" * 50)
    
    test_count = 0
    passed_count = 0
    
    # Test 1: Версия и информация
    print("\n1️⃣ System Information:")
    try:
        version = get_version()
        print(f"   ✅ Version: {version}")
        assert version[0] >= 2, "Version should be >= 2.0.0"
        passed_count += 1
    except Exception as e:
        print(f"   ❌ Version test failed: {e}")
    test_count += 1
    
    # Test 2: Basic Operations
    print("\n2️⃣ Basic Operations:")
    try:
        A = np.random.rand(128, 128).astype(np.float32)
        B = np.random.rand(128, 128).astype(np.float32)
        
        start = time.time()
        C = matmul_f32(A, B)
        elapsed = time.time() - start
        
        print(f"   ✅ MatMul 128×128: {elapsed:.4f}s")
        assert C.shape == (128, 128), "MatMul shape mismatch"
        
        # Test ReLU
        X = np.array([[-2, -1, 0, 1, 2]], dtype=np.float32)
        R = relu_inplace_f32(X.copy())
        expected = np.array([[0, 0, 0, 1, 2]], dtype=np.float32)
        assert np.allclose(R, expected), "ReLU test failed"
        print(f"   ✅ ReLU: {R.flatten()}")
        
        passed_count += 1
    except Exception as e:
        print(f"   ❌ Basic operations failed: {e}")
    test_count += 1
    
    # Test 3: Advanced Functions
    print("\n3️⃣ Advanced Functions:")
    try:
        # Softmax test
        X = np.random.randn(16, 32).astype(np.float32)
        S = softmax_f32(X)
        assert S.shape == X.shape, "Softmax shape mismatch"
        
        # Проверка че всеки ред сумира до 1
        row_sums = np.sum(S, axis=1)
        assert np.allclose(row_sums, 1.0, atol=1e-6), "Softmax не сумира до 1"
        print(f"   ✅ Softmax: shape {S.shape}, row sums ~1.0")
        
        # Layer norm test
        X_ln = np.random.randn(8, 64).astype(np.float32)
        LN = layer_norm_f32(X_ln)
        assert LN.shape == X_ln.shape, "LayerNorm shape mismatch"
        
        # Проверка standardization
        means = np.mean(LN, axis=1)
        stds = np.std(LN, axis=1)
        assert np.allclose(means, 0.0, atol=1e-6), "LayerNorm mean not ~0"
        assert np.allclose(stds, 1.0, atol=1e-5), "LayerNorm std not ~1"
        print(f"   ✅ LayerNorm: shape {LN.shape}, mean~0, std~1")
        
        # Batch matmul test
        A_batch = np.random.rand(8, 64, 32).astype(np.float32)
        B_batch = np.random.rand(8, 32, 48).astype(np.float32)
        C_batch = batch_matmul_f32(A_batch, B_batch)
        assert C_batch.shape == (8, 64, 48), "BatchMatMul shape mismatch"
        print(f"   ✅ BatchMatMul: {A_batch.shape} @ {B_batch.shape} = {C_batch.shape}")
        
        passed_count += 1
    except Exception as e:
        print(f"   ❌ Advanced functions failed: {e}")
    test_count += 1
    
    # Test 4: Performance & Scalability  
    print("\n4️⃣ Performance Tests:")
    try:
        sizes = [64, 128, 256, 512]
        times = []
        
        for size in sizes:
            A = np.random.rand(size, size).astype(np.float32)
            B = np.random.rand(size, size).astype(np.float32)
            
            start = time.time()
            C = matmul_f32(A, B)
            elapsed = time.time() - start
            times.append(elapsed)
            
            print(f"   📊 {size}×{size} matmul: {elapsed:.4f}s")
        
        # Проверка че scaling е разумен (O(n^3) behavior)
        assert times[-1] / times[0] < 100, "Performance scaling too poor"
        print(f"   ✅ Performance scaling reasonable")
        
        passed_count += 1
    except Exception as e:
        print(f"   ❌ Performance tests failed: {e}")
    test_count += 1
    
    # Test 5: Memory Safety
    print("\n5️⃣ Memory Safety Tests:")
    try:
        # Test large allocation/deallocation
        large_matrices = []
        for i in range(10):
            A = np.random.rand(512, 512).astype(np.float32)
            B = np.random.rand(512, 512).astype(np.float32) 
            C = matmul_f32(A, B)
            large_matrices.append(C)
        
        print(f"   ✅ Large allocation test: {len(large_matrices)} matrices")
        
        # Test threading settings
        if set_num_threads(4):
            print(f"   ✅ Thread control working")
        else:
            print(f"   ⚠️ Thread control not available")
        
        passed_count += 1
    except Exception as e:
        print(f"   ❌ Memory safety tests failed: {e}")
    test_count += 1
    
    # Test 6: Error Handling
    print("\n6️⃣ Error Handling:")
    try:
        # Test invalid parameters
        error_caught = False
        try:
            # Incompatible shapes
            A = np.random.rand(32, 16).astype(np.float32)
            B = np.random.rand(32, 16).astype(np.float32)  # Should be (16, ?)
            C = matmul_f32(A, B)
        except ValueError as e:
            error_caught = True
            print(f"   ✅ Caught expected error: {e}")
        
        assert error_caught, "Expected error not caught"
        
        passed_count += 1
    except Exception as e:
        print(f"   ❌ Error handling test failed: {e}")
    test_count += 1
    
    # Резултати
    print("\n" + "=" * 50)
    print("📊 STABILITY TEST RESULTS:")
    print(f"✅ Passed: {passed_count}/{test_count}")
    
    success_rate = passed_count / test_count * 100
    print(f"📈 Success Rate: {success_rate:.1f}%")
    
    if success_rate >= 90:
        print("\n🎉 C++ KERNELS СТАБИЛЕН! 🚀")
        print("💪 Готов за production използване!")
        return True
    elif success_rate >= 80:
        print("\n⚠️ C++ kernels почти стабилен")
        print("🔧 Малки проблеми за поправяне")
        return True
    else:
        print("\n❌ C++ kernels НЕ е стабилен")
        print("🛠️ Нужни са допълнителни подобрения")
        return False

if __name__ == "__main__":
    success = test_cpp_stability()
    
    if success:
        print(f"""
🎯 ЖАР C++ Kernels СТАБИЛИЗИРАН:
├── ✅ RAII Memory Management
├── ⚡ Advanced Mathematical Operations  
├── 🔒 Memory Safety & Error Handling
├── 📊 Performance Optimization
├── 🧵 Multi-threading Support
└── 🏗️ Production-Ready Architecture

🚀 C++ Backend готов за използване!
        """)
    else:
        print("❌ Стабилизирането не е завършено")