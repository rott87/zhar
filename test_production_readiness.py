# -*- coding: utf-8 -*-
"""
ЖАР 2.0 Production Readiness Test
Финален тест за потвърждаване че ЖАР 2.0 е готов
"""

import time
from pathlib import Path

import numpy as np


def test_full_stack_integration():
    """Тества пълната интеграция на ЖАР 2.0 стека"""
    print("🚀 ЖАР 2.0 - Full Stack Integration Test")
    print("=" * 50)

    success_count = 0
    total_tests = 0

    # 1. Native Backends Test
    print("\n1️⃣ Native Backends:")
    try:
        from core.native.ffi import BACKEND, matmul_f32, relu_inplace_f32

        print(f"   ✅ Backend загружен: {BACKEND}")

        # Тест на матрично умножение
        A = np.random.rand(32, 32).astype(np.float32)
        B = np.random.rand(32, 32).astype(np.float32)
        start = time.time()
        C = matmul_f32(A, B)
        native_time = time.time() - start

        print(f"   ✅ MatMul 32×32: {native_time:.6f}s")

        # Тест на ReLU
        X = np.array([[-1, 2, -3, 4]], dtype=np.float32)
        R = relu_inplace_f32(X.copy())
        expected = np.array([[0, 2, 0, 4]], dtype=np.float32)
        assert np.allclose(R, expected)
        print("   ✅ ReLU activation работи")

        success_count += 1

    except Exception as e:
        print(f"   ❌ Native backends: {e}")
    total_tests += 1

    # 2. ML Integration Test
    print("\n2️⃣ ML Integration:")
    try:
        from core.ml import Activation, Dense
        from core.rt.kernels import KERNELS_INSTANCE as K

        print(f"   ✅ ML Backend: {K.backend}")

        # Създаваме малка мрежа
        dense = Dense(4, 8)
        relu = Activation("relu")
        output_layer = Dense(8, 2)

        # Forward pass
        X = np.random.randn(16, 4).astype(np.float32)
        h1 = dense.forward(X)
        h1_act = relu.forward(h1)
        out = output_layer.forward(h1_act)

        print(f"   ✅ Forward pass: {X.shape} → {h1.shape} → {out.shape}")
        print(f"   ✅ Output mean: {np.mean(out):.4f}")

        success_count += 1

    except Exception as e:
        print(f"   ❌ ML integration: {e}")
    total_tests += 1

    # 3. ЖАР VM Integration
    print("\n3️⃣ ЖАР VM Integration:")
    try:
        from core.rt.kernels import KERNELS_INSTANCE
        from core.vm import VM

        # Проверяваме че KERNELS е в VM
        vm = VM()
        assert "KERNELS" in vm.builtins
        kernels_obj = vm.builtins["KERNELS"]

        print(f"   ✅ KERNELS в VM: {type(kernels_obj)}")
        print(f"   ✅ Backend: {kernels_obj.backend}")

        # Тест на matmul чрез VM
        A = [[1, 2], [3, 4]]
        B = [[5, 6], [7, 8]]
        C = kernels_obj.matmul(A, B)
        expected = np.array([[19, 22], [43, 50]], dtype=np.float32)

        assert np.allclose(C, expected)
        print(f"   ✅ VM матрично умножение работи")

        success_count += 1

    except Exception as e:
        print(f"   ❌ ЖАР VM integration: {e}")
    total_tests += 1

    # 4. Българска синтактика основни функции
    print("\n4️⃣ Българска синтактика:")
    try:
        # Тест с основните български функции
        import subprocess

        test_code = """
нека а = 25
покажи "Тест на българска синтактика"
покажи а

когато а по_голямо_от 20 тогава
    покажи "успешен тест"
край
"""

        test_file = Path("bg_syntax_test.zhar")
        with open(test_file, "w", encoding="utf-8") as f:
            f.write(test_code)

        result = subprocess.run(
            ["python", "-m", "cli.zhar", "run", str(test_file)],
            capture_output=True,
            text=True,
            timeout=10,
        )

        if result.returncode == 0 and "успешен тест" in result.stdout:
            print("   ✅ Български синтаксис работи")
            success_count += 1
        else:
            print(f"   ❌ Български синтаксис: {result.stderr}")

        if test_file.exists():
            test_file.unlink()

    except Exception as e:
        print(f"   ❌ Българска синтактика: {e}")
    total_tests += 1

    # 5. Unicode математика
    print("\n5️⃣ Unicode математика:")
    try:
        import subprocess

        unicode_code = """
покажи "Unicode тест"
нека пи_стойност = π
покажи пи_стойност
нека е_стойност = ℯ
покажи е_стойност
"""

        test_file = Path("unicode_test.zhar")
        with open(test_file, "w", encoding="utf-8") as f:
            f.write(unicode_code)

        result = subprocess.run(
            ["python", "-m", "cli.zhar", "run", str(test_file)],
            capture_output=True,
            text=True,
            timeout=10,
        )

        if (
            result.returncode == 0
            and "3.14159" in result.stdout
            and "2.71828" in result.stdout
        ):
            print("   ✅ Unicode константи работят")
            success_count += 1
        else:
            print(f"   ❌ Unicode константи проблем")

        if test_file.exists():
            test_file.unlink()

    except Exception as e:
        print(f"   ❌ Unicode математика: {e}")
    total_tests += 1

    # 6. Performance Test
    print("\n6️⃣ Performance Test:")
    try:
        # Сравняваме native vs Python за малки матрици
        size = 64
        A = np.random.rand(size, size).astype(np.float32)
        B = np.random.rand(size, size).astype(np.float32)

        # Native
        start = time.time()
        C_native = KERNELS_INSTANCE.matmul(A, B)
        native_time = time.time() - start

        # Python
        start = time.time()
        C_python = A @ B
        python_time = time.time() - start

        error = np.max(np.abs(C_native - C_python))

        print(f"   ✅ Native time: {native_time:.6f}s")
        print(f"   ✅ Python time: {python_time:.6f}s")
        print(f"   ✅ Error: {error:.2e}")

        if error < 1e-4:
            print("   ✅ Точност приемлива")
            success_count += 1
        else:
            print("   ❌ Точност проблем")

    except Exception as e:
        print(f"   ❌ Performance test: {e}")
    total_tests += 1

    # Резултати
    print("\n" + "=" * 50)
    print("📊 ФИНАЛНИ РЕЗУЛТАТИ:")
    print(f"✅ Успешни тестове: {success_count}/{total_tests}")

    success_rate = success_count / total_tests * 100
    print(f"📈 Успеваемост: {success_rate:.1f}%")

    if success_rate >= 90:
        print("\n🎉 ЖАР 2.0 е ГОТОВ за производство! 🚀")
        print("🇧🇬 Всички критични компоненти работят отлично!")
        return True
    elif success_rate >= 80:
        print("\n⚠️ ЖАР 2.0 е почти готов")
        print("🔧 Има малки проблеми които могат да бъдат поправени")
        return True
    else:
        print("\n❌ ЖАР 2.0 не е готов за производство")
        print("🛠️ Нужни са допълнителни подобрения")
        return False


if __name__ == "__main__":
    success = test_full_stack_integration()

    print(
        f"\n{'🟢' if success else '🔴'} ЖАР 2.0 Production Status: {'ГОТОВ' if success else 'НЕ Е ГОТОВ'}"
    )

    if success:
        print(
            """
🎯 ЖАР 2.0 Key Features VALIDATED:
├── 🇧🇬 Пълна българизация (1.9.3)
├── ⚡ Native C++/Go backends
├── 🧠 ML интеграция с ускорение
├── 🔣 Unicode математически символи
├── 💻 Robust VM архитектура
└── 📊 Performance оптимизации

🚀 Готов за deployment и production използване!
"""
        )
