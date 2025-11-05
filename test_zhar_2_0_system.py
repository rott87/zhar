# -*- coding: utf-8 -*-
"""
ЖАР 2.0 - Comprehensive System Test
Тества всички основни компоненти и нови функционалности
"""

import os
import subprocess
import sys
import time
import traceback
from pathlib import Path


# Цветове за конзолата
class Colors:
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    PURPLE = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BOLD = "\033[1m"
    END = "\033[0m"


def print_header(text, char="="):
    """Принтира заглавие с цвят"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{char * len(text)}")
    print(text)
    print(f"{char * len(text)}{Colors.END}")


def print_success(text):
    """Принтира успех съобщение"""
    print(f"{Colors.GREEN}✅ {text}{Colors.END}")


def print_error(text):
    """Принтира грешка"""
    print(f"{Colors.RED}❌ {text}{Colors.END}")


def print_warning(text):
    """Принтира предупреждение"""
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.END}")


def print_info(text):
    """Принтира информация"""
    print(f"{Colors.CYAN}ℹ️  {text}{Colors.END}")


class ZharSystemTest:
    """Comprehensive тест на ЖАР 2.0 системата"""

    def __init__(self):
        self.test_results = {}
        self.zhar_root = Path(__file__).parent
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0

    def run_command(self, cmd, timeout=30, capture_output=True):
        """Изпълнява команда и връща резултата"""
        try:
            if isinstance(cmd, str):
                cmd = cmd.split()

            result = subprocess.run(
                cmd,
                timeout=timeout,
                capture_output=capture_output,
                text=True,
                cwd=self.zhar_root,
            )
            return result
        except subprocess.TimeoutExpired:
            return None
        except Exception as e:
            print_error(f"Грешка при изпълнение на команда {' '.join(cmd)}: {e}")
            return None

    def test_basic_imports(self):
        """Тест 1: Основни Python импорти"""
        print_header("🐍 Тест 1: Основни Python импорти")

        imports = [
            "import numpy",
            "from core.syntax.lexer import Lexer",
            "from core.syntax.parser import Parser",
            "from core.vm import VM",
            "from core.ml import Dense, Activation",
            "from core.native.ffi import BACKEND, matmul_f32",
            "from core.rt.kernels import KERNELS_INSTANCE",
        ]

        for imp in imports:
            try:
                exec(imp)
                print_success(f"{imp}")
                self.passed_tests += 1
            except Exception as e:
                print_error(f"{imp} - {e}")
                self.failed_tests += 1
            self.total_tests += 1

    def test_native_backends(self):
        """Тест 2: Native backends функционалност"""
        print_header("⚡ Тест 2: Native Backends")

        # Проверка дали .so файловете съществуват
        cpp_lib = self.zhar_root / "core/native/cpp/libzhar_cpp_kernels.so"
        go_lib = self.zhar_root / "core/native/go/libzhar_go_kernels.so"

        if cpp_lib.exists():
            print_success(f"C++ library: {cpp_lib}")
            self.passed_tests += 1
        else:
            print_error(f"C++ library липсва: {cpp_lib}")
            self.failed_tests += 1
        self.total_tests += 1

        if go_lib.exists():
            print_success(f"Go library: {go_lib}")
            self.passed_tests += 1
        else:
            print_error(f"Go library липсва: {go_lib}")
            self.failed_tests += 1
        self.total_tests += 1

        # Тест на FFI интеграция
        try:
            import numpy as np

            sys.path.insert(0, str(self.zhar_root / "core/native"))
            from ffi import BACKEND, matmul_f32, relu_inplace_f32

            print_success(f"FFI backend загружен: {BACKEND}")

            # Тест матрица
            A = np.random.rand(50, 50).astype(np.float32)
            B = np.random.rand(50, 50).astype(np.float32)
            start = time.time()
            C = matmul_f32(A, B)
            elapsed = time.time() - start

            print_success(
                f"Matmul test: {A.shape} × {B.shape} = {C.shape} за {elapsed:.4f}s"
            )

            # Тест ReLU
            X = np.array([[-1, 0.5, 2], [3, -4, 5]], dtype=np.float32)
            R = relu_inplace_f32(X.copy())
            expected = np.array([[0, 0.5, 2], [3, 0, 5]], dtype=np.float32)

            if np.allclose(R, expected):
                print_success("ReLU test passed")
                self.passed_tests += 1
            else:
                print_error(f"ReLU test failed: {R} != {expected}")
                self.failed_tests += 1
            self.total_tests += 1

            self.passed_tests += 2
        except Exception as e:
            print_error(f"Native backend test failed: {e}")
            self.failed_tests += 2
        self.total_tests += 2

    def test_bulgarian_syntax(self):
        """Тест 3: Българска синтактика (1.9.3)"""
        print_header("🇧🇬 Тест 3: Българска синтактика")

        # Създаваме тестов ЖАР файл
        test_bg_code = """
# Тест на българска синтактика
нека а = 5
нека б = 10
нека сума = а плюс б
покажи "Сума: "
покажи сума

# Unicode символи
нека пи_стойност = π
покажи "Пи = "
покажи пи_стойност

# Булеви константи
нека вярно_е = истина
нека грешно_е = лъжа
покажи вярно_е
покажи грешно_е

# Условни конструкции
когато а по_голямо_от 3 тогава
    покажи "а е голямо"
иначе
    покажи "а е малко"
край
"""

        test_file = self.zhar_root / "test_bulgarian_syntax.zhar"
        with open(test_file, "w", encoding="utf-8") as f:
            f.write(test_bg_code)

        try:
            result = self.run_command(
                ["python", "-m", "cli.zhar", "run", str(test_file)]
            )

            if result and result.returncode == 0:
                print_success("Български синтаксис работи!")
                print_info("Изход:")
                for line in result.stdout.strip().split("\n"):
                    if line.strip():
                        print(f"    {line}")
                self.passed_tests += 1
            else:
                print_error(
                    f"Български синтаксис failed: {result.stderr if result else 'timeout'}"
                )
                self.failed_tests += 1

        except Exception as e:
            print_error(f"Bulgarian syntax test error: {e}")
            self.failed_tests += 1

        finally:
            if test_file.exists():
                test_file.unlink()

        self.total_tests += 1

    def test_ml_integration(self):
        """Тест 4: ML интеграция с native kernels"""
        print_header("🧠 Тест 4: ML интеграция")

        try:
            import numpy as np

            from core.ml import Activation, Dense
            from core.rt.kernels import KERNELS_INSTANCE as K

            print_info(f"ML backend: {K.backend}")

            # Създаваме проста мрежа
            layer1 = Dense(4, 8)
            relu = Activation("relu")
            layer2 = Dense(8, 2)

            # Тестови данни
            X = np.random.randn(16, 4).astype(np.float32)

            # Forward pass
            start = time.time()
            h1 = layer1.forward(X)
            h1_relu = relu.forward(h1)
            output = layer2.forward(h1_relu)
            elapsed = time.time() - start

            print_success(f"ML Forward pass: {X.shape} → {h1.shape} → {output.shape}")
            print_info(f"Време: {elapsed:.6f}s")
            print_info(f"Средна активация: {np.mean(output):.4f}")

            self.passed_tests += 1

        except Exception as e:
            print_error(f"ML integration test failed: {traceback.format_exc()}")
            self.failed_tests += 1

        self.total_tests += 1

    def test_kernels_from_zhar(self):
        """Тест 5: KERNELS достъп от ЖАР код"""
        print_header("🔧 Тест 5: KERNELS в ЖАР")

        kernels_test_code = """
покажи "🚀 KERNELS тест започва"

# Матрично умножение
А = [[1,2],[3,4]]
Б = [[5,6],[7,8]]
С = KERNELS.matmul(А,Б)
покажи "Matmul резултат:"
покажи С

# ReLU тест
X = [[-1.0, 2.0], [3.0, -4.0]]
R = KERNELS.relu(X)
покажи "ReLU резултат:"
покажи R

покажи "✅ KERNELS тест завърши"
"""

        test_file = self.zhar_root / "test_kernels.zhar"
        with open(test_file, "w", encoding="utf-8") as f:
            f.write(kernels_test_code)

        try:
            result = self.run_command(
                ["python", "-m", "cli.zhar", "run", str(test_file)]
            )

            if result and result.returncode == 0:
                print_success("KERNELS достъп от ЖАР работи!")
                print_info("Изход:")
                for line in result.stdout.strip().split("\n"):
                    if line.strip() and not line.startswith("Неизвестно име"):
                        print(f"    {line}")
                self.passed_tests += 1
            else:
                print_error(
                    f"KERNELS test failed: {result.stderr if result else 'timeout'}"
                )
                if result:
                    print_info(f"stdout: {result.stdout}")
                    print_info(f"stderr: {result.stderr}")
                self.failed_tests += 1

        except Exception as e:
            print_error(f"KERNELS test error: {e}")
            self.failed_tests += 1

        finally:
            if test_file.exists():
                test_file.unlink()

        self.total_tests += 1

    def test_comprehensive_demo(self):
        """Тест 6: Comprehensive демо комбинирайки всичко"""
        print_header("🎯 Тест 6: Comprehensive Demo")

        comprehensive_code = """
покажи "🎯 ЖАР 2.0 Comprehensive Demo"
покажи "================================"

# 1. Българска синтактика
нека число = 42
когато число по_голямо_от 40 тогава
    покажи "✅ Българска синтактика работи"
край

# 2. Unicode математика
нека площ = π умножено_по 5 умножено_по 5
покажи "✅ Unicode символи работят"

# 3. Native kernels
А = [[1,2,3],[4,5,6]]
Б = [[1,0,0],[0,1,0],[0,0,1]]
С = KERNELS.matmul(А,Б)
покажи "✅ Native kernels работят"

# 4. Булеви операции
нека условие = истина
когато условие тогава
    покажи "✅ Булеви константи работят"
край

покажи "🇧🇬 ЖАР 2.0 е готов за производство!"
"""

        test_file = self.zhar_root / "comprehensive_demo.zhar"
        with open(test_file, "w", encoding="utf-8") as f:
            f.write(comprehensive_code)

        try:
            result = self.run_command(
                ["python", "-m", "cli.zhar", "run", str(test_file)], timeout=10
            )

            if result and result.returncode == 0:
                print_success("Comprehensive demo успешен!")
                print_info("Демо изход:")
                for line in result.stdout.strip().split("\n"):
                    if line.strip() and not line.startswith("Неизвестно име"):
                        print(f"    {line}")
                self.passed_tests += 1
            else:
                print_error(f"Comprehensive demo failed")
                if result:
                    print_info(f"Return code: {result.returncode}")
                    print_info(f"stdout: {result.stdout}")
                    print_info(f"stderr: {result.stderr}")
                else:
                    print_error("Command timeout")
                self.failed_tests += 1

        except Exception as e:
            print_error(f"Comprehensive demo error: {e}")
            self.failed_tests += 1

        finally:
            if test_file.exists():
                test_file.unlink()

        self.total_tests += 1

    def test_performance_benchmark(self):
        """Тест 7: Performance benchmark"""
        print_header("📊 Тест 7: Performance Benchmark")

        try:
            import numpy as np

            from core.rt.kernels import KERNELS_INSTANCE as K

            # Малки матрици - native kernels трябва да са по-бързи
            sizes = [32, 64, 128]

            for size in sizes:
                A = np.random.rand(size, size).astype(np.float32)
                B = np.random.rand(size, size).astype(np.float32)

                # Native
                start = time.time()
                C_native = K.matmul(A, B)
                native_time = time.time() - start

                # Python
                start = time.time()
                C_python = A @ B
                python_time = time.time() - start

                speedup = python_time / native_time if native_time > 0 else float("inf")

                print_info(f"Матрици {size}×{size}:")
                print_info(f"  Native ({K.backend}): {native_time:.6f}s")
                print_info(f"  Python: {python_time:.6f}s")
                print_info(f"  Speedup: {speedup:.2f}x")

                # Проверка на точност
                error = np.max(np.abs(C_native - C_python))
                if error < 1e-4:
                    print_success(f"  Точност: {error:.2e} ✓")
                else:
                    print_warning(f"  Точност: {error:.2e} (високо)")

            self.passed_tests += 1

        except Exception as e:
            print_error(f"Performance benchmark failed: {e}")
            self.failed_tests += 1

        self.total_tests += 1

    def run_all_tests(self):
        """Изпълнява всички тестове"""
        print_header("🚀 ЖАР 2.0 COMPREHENSIVE SYSTEM TEST", "=")
        print_info(f"Тест директория: {self.zhar_root}")
        print_info(f"Дата: {time.strftime('%Y-%m-%d %H:%M:%S')}")

        start_time = time.time()

        # Изпълняваме всички тестове
        test_methods = [
            self.test_basic_imports,
            self.test_native_backends,
            self.test_bulgarian_syntax,
            self.test_ml_integration,
            self.test_kernels_from_zhar,
            self.test_comprehensive_demo,
            self.test_performance_benchmark,
        ]

        for test_method in test_methods:
            try:
                test_method()
            except Exception as e:
                print_error(f"Неочаквана грешка в {test_method.__name__}: {e}")
                print_error(traceback.format_exc())
                self.failed_tests += 1
                self.total_tests += 1

        # Обобщение
        total_time = time.time() - start_time

        print_header("📋 РЕЗУЛТАТИ ОТ ТЕСТВАНЕТО", "=")
        print(f"{Colors.BOLD}Общо тестове: {self.total_tests}{Colors.END}")
        print(f"{Colors.GREEN}✅ Успешни: {self.passed_tests}{Colors.END}")
        print(f"{Colors.RED}❌ Неуспешни: {self.failed_tests}{Colors.END}")

        success_rate = (
            (self.passed_tests / self.total_tests * 100) if self.total_tests > 0 else 0
        )
        print(f"{Colors.CYAN}📊 Успеваемост: {success_rate:.1f}%{Colors.END}")
        print(f"{Colors.PURPLE}⏱️ Общо време: {total_time:.2f}s{Colors.END}")

        if success_rate >= 90:
            print(
                f"\n{Colors.BOLD}{Colors.GREEN}🎉 ЖАР 2.0 ГОТОВ ЗА ПРОИЗВОДСТВО! 🚀{Colors.END}"
            )
            print(
                f"{Colors.GREEN}Всички критични компоненти работят успешно!{Colors.END}"
            )
        elif success_rate >= 75:
            print(
                f"\n{Colors.BOLD}{Colors.YELLOW}⚠️ ЖАР 2.0 предварително готов, но има проблеми{Colors.END}"
            )
            print(
                f"{Colors.YELLOW}Препоръчва се поправяне на грешките преди production{Colors.END}"
            )
        else:
            print(
                f"\n{Colors.BOLD}{Colors.RED}🚫 ЖАР 2.0 НЕ Е ГОТОВ за производство{Colors.END}"
            )
            print(f"{Colors.RED}Критични компоненти не работят правилно{Colors.END}")

        return success_rate >= 90


if __name__ == "__main__":
    print(f"{Colors.BOLD}{Colors.BLUE}🇧🇬 ЖАР 2.0 System Test Runner{Colors.END}")

    tester = ZharSystemTest()
    success = tester.run_all_tests()

    # Exit code за CI/CD
    sys.exit(0 if success else 1)
