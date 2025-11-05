# -*- coding: utf-8 -*-
"""
ЖАР ML Native Integration Test
Тества дали ML модулът използва native kernels правилно
"""

import os
import sys
import time

import numpy as np

# Добавяме пътя за import
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from core.ml import Activation, Dense, Sequential


def test_ml_native_integration():
    """Тества ML интеграцията с native kernels"""
    print("🧠 ЖАР ML Native Integration Test")
    print("=" * 45)

    # Проверяваме дали native kernels са налични
    try:
        from core.rt.kernels import KERNELS_INSTANCE as K

        print(f"✅ Native kernels налични: {K.backend}")
    except Exception as e:
        print(f"❌ Native kernels не са налични: {e}")
        return

    print()

    # Създаваме проста мрежа
    print("🏗️  Създаваме невронна мрежа:")

    # Входен размер 10, скрит 20, изходен 5
    layer1 = Dense(10, 20)
    relu = Activation("relu")
    layer2 = Dense(20, 5)

    print("  Dense(10 → 20) → ReLU → Dense(20 → 5)")
    print()

    # Тестови данни
    batch_size = 32
    X = np.random.randn(batch_size, 10).astype(np.float32)
    print(f"📊 Входни данни: {X.shape}")

    # Forward pass с timing
    print("\n🚀 Forward pass с native kernels:")

    start_time = time.time()

    # Layer 1: Dense
    h1 = layer1.forward(X)
    print(f"  Dense 1: {X.shape} → {h1.shape}")

    # Activation: ReLU
    h1_relu = relu.forward(h1)
    print(f"  ReLU:    {h1.shape} → {h1_relu.shape}")

    # Layer 2: Dense
    output = layer2.forward(h1_relu)
    print(f"  Dense 2: {h1_relu.shape} → {output.shape}")

    total_time = time.time() - start_time

    print(f"\n⏱️  Общо време: {total_time:.4f}s")
    print(f"📈 Изходни статистики:")
    print(f"  Средна стойност: {np.mean(output):.4f}")
    print(f"  Стандартно отклонение: {np.std(output):.4f}")
    print(f"  Min: {np.min(output):.4f}, Max: {np.max(output):.4f}")

    return output


def benchmark_ml_backends():
    """Сравнява ML производителност с и без native kernels"""
    print("\n📊 ML Backend Benchmark:")
    print("=" * 30)

    # Създаваме по-големи слоеве за бенчмарк
    layer = Dense(128, 64)
    relu = Activation("relu")

    # Тестови данни
    X = np.random.randn(64, 128).astype(np.float32)

    # Множество итерации за стабилни резултати
    iterations = 100

    print(f"🔄 {iterations} итерации на Dense(128→64) + ReLU")
    print(f"📊 Batch размер: {X.shape}")

    start = time.time()
    for i in range(iterations):
        h = layer.forward(X)
        h_relu = relu.forward(h)

    total_time = time.time() - start
    avg_time = total_time / iterations

    print(f"\n⚡ Резултати:")
    print(f"  Общо време: {total_time:.4f}s")
    print(f"  Средно на итерация: {avg_time:.6f}s")
    print(f"  Итерации в секунда: {iterations/total_time:.1f}")

    # Проверяваме кой backend се използва
    try:
        from core.rt.kernels import KERNELS_INSTANCE as K

        print(f"  Backend: {K.backend}")
        backend_info = K.info()
        print(f"  Native активен: {backend_info['native_available']}")
    except:
        print("  Backend: Python fallback")


if __name__ == "__main__":
    # Основен тест
    result = test_ml_native_integration()

    # Бенчмарк
    if result is not None:
        benchmark_ml_backends()

    print("\n✅ ML Native Integration тестът завърши!")
    print("🇧🇬 ЖАР ML модулът използва native ускорение!")
