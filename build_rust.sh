#!/bin/bash

# Build script за ЖАР Rust Core
# Компилира Rust компонентите и ги интегрира с Python

echo "🔧 Започване на компилация на ЖАР Rust Core..."

# Проверка дали Rust е инсталиран
if ! command -v rustc &> /dev/null; then
    echo "❌ Rust не е намерен! Моля инсталирайте Rust от https://rustup.rs/"
    exit 1
fi

# Проверка дали maturin е инсталиран
if ! command -v maturin &> /dev/null; then
    echo "📦 Инсталиране на maturin..."
    pip install maturin
fi

# Навигация до rust_core директорията
cd rust_core || exit 1

echo "🏗️ Компилиране в debug mode..."
cargo check
if [ $? -ne 0 ]; then
    echo "❌ Грешки при check!"
    exit 1
fi

echo "🚀 Компилиране в release mode..."
cargo build --release
if [ $? -ne 0 ]; then
    echo "❌ Грешки при release build!"
    exit 1
fi

echo "🐍 Генериране на Python wheel..."
maturin develop --release
if [ $? -ne 0 ]; then
    echo "❌ Грешки при maturin develop!"
    exit 1
fi

echo "✅ Компилацията завърши успешно!"

# Връщане към root директорията
cd .. || exit 1

echo "🧪 Тестване на интеграцията..."

# Тест на Rust core модула
python3 -c "
try:
    import zhar_core
    print('✅ zhar_core модулът е зареден успешно')
    
    info = zhar_core.get_rust_info()
    print(f'📊 Rust backend info: {info}')
    
    # Тест на VM създаване
    vm_info = zhar_core.create_vm()
    print(f'🖥️ VM създаден: {vm_info}')
    
    # Benchmark тест
    benchmark = zhar_core.benchmark_rust_vs_python(1000)
    print(f'⚡ Benchmark: {benchmark[\"rust_time\"]:.6f}s за 1000 итерации')
    
except ImportError as e:
    print(f'❌ Грешка при импортиране: {e}')
    exit(1)
except Exception as e:
    print(f'❌ Грешка при тестване: {e}')
    exit(1)
"

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 ЖАР Rust Core е готов за употреба!"
    echo "📚 Модулът може да се използва с: import zhar_core"
    echo ""
    echo "Налични функции:"
    echo "  - zhar_core.get_rust_info()     # Информация за Rust backend"
    echo "  - zhar_core.create_vm()         # Създаване на VM"
    echo "  - zhar_core.benchmark_*()       # Performance тестове"
else
    echo "❌ Тестването неуспешно!"
    exit 1
fi