#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ЖАР Central FFI Adapter - Демо скрипт
=====================================

Този скрипт демонстрира как Rust служи като централен FFI адаптер
за свързване на всички ядра в ЖАР екосистемата.

Автор: ЖАР Development Team
Версия: 2.1.0
"""

import sys
import os


def main():
    print("🔥 ЖАР (ZHAR) Central FFI Adapter Demo")
    print("=" * 50)
    print()

    # Добавяне на Rust модул към Python path
    rust_path = os.path.join(os.getcwd(), "rust_core", "target", "debug")
    sys.path.insert(0, rust_path)

    try:
        # Опитваме да заредим Rust модула
        import zhar_core  # type: ignore

        print("✅ ЖАР Rust модул зареден успешно!")
        print(f"📝 {zhar_core.version()}")
        print()

        # Създаване на FFI адаптер
        print("🔧 Създаване на Central FFI Adapter...")
        adapter = zhar_core.create_adapter()
        print("✅ Адаптер създаден успешно!")
        print()

        # Показване на първоначалния статус
        print("📊 Първоначален статус на системата:")
        print(adapter.status())
        print()

        # Инициализиране на всички ядра
        print("🚀 Инициализиране на всички ядра...")
        print()

        print("1️⃣  Инициализиране на C++ ядро за високопроизводителни операции...")
        adapter.initialize_cpp()

        print("2️⃣  Инициализиране на Go ядро за паралелни мрежови услуги...")
        adapter.initialize_go()

        print("3️⃣  Инициализиране на Python ядро за ML/AI интелигентност...")
        adapter.initialize_python()

        print()
        print("📊 Финален статус на системата:")
        print(adapter.status())
        print()

        # Демонстрация на операции в различните ядра
        print("🧪 Демонстрация на операции в различните ядра:")
        print("-" * 50)
        print()

        # Математически операции в C++
        print("🔢 Математически операции (C++ ядро):")
        math_ops = [
            "fibonacci(100)",
            "prime_factorization(1024)",
            "matrix_multiplication(512x512)",
            "fast_fourier_transform(audio_data)",
        ]

        for op in math_ops:
            result = adapter.execute(op, "cpp")
            print(f"   → {result}")
        print()

        # Мрежови операции в Go
        print("🌐 Мрежови и паралелни операции (Go ядро):")
        network_ops = [
            "http_server_start(port=8080)",
            "concurrent_websockets(1000_connections)",
            "distributed_computing(cluster_nodes)",
            "microservice_orchestration",
        ]

        for op in network_ops:
            result = adapter.execute(op, "go")
            print(f"   → {result}")
        print()

        # ML/AI операции в Python
        print("🧠 Machine Learning операции (Python ядро):")
        ml_ops = [
            "neural_network_training(deep_model)",
            "natural_language_processing(text)",
            "computer_vision(image_recognition)",
            "data_analytics(big_dataset)",
        ]

        for op in ml_ops:
            result = adapter.execute(op, "python")
            print(f"   → {result}")
        print()

        # Безопасни операции в Rust
        print("🦀 Безопасни системни операции (Rust ядро):")
        rust_ops = [
            "memory_safe_allocation(large_buffer)",
            "concurrent_threads_management",
            "zero_copy_data_processing",
            "cross_platform_system_calls",
        ]

        for op in rust_ops:
            result = adapter.execute(op, "rust")
            print(f"   → {result}")
        print()

        # Заключение
        print("🎯 Заключение:")
        print("-" * 20)
        print("✅ ЖАР сега използва Rust като централен FFI адаптер")
        print("✅ Всички ядра (C++, Go, Python, Rust) работят заедно")
        print("✅ Всяко ядро се специализира в своята област:")
        print("   • C++ → Висока производителност")
        print("   • Go → Паралелизъм и мрежови услуги")
        print("   • Python → ML/AI и бърза разработка")
        print("   • Rust → Безопасност и системно програмиране")
        print()
        print("🚀 ЖАР е готов за многоядрена разработка! 🎉")

    except ImportError as e:
        print(f"❌ Грешка при импортиране: {e}")
        print("💡 Уверете се, че сте компилирали Rust модула с ./build_rust.sh")
        return 1

    except (RuntimeError, ValueError, OSError) as e:
        print(f"❌ Грешка при изпълнение: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
