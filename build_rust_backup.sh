#!/bin/bash

# Build script за ЖАР Rust Central FFI Adapter
# Компилира Rust като централен адаптер за всички ядра

echo "🔧 Започване на компилация на ЖАР Rust Central FFI Adapter..."
echo "📋 Архитектура: Rust (централен адаптер) ↔ C++/Go/Python ядра"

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

echo "🔍 Проверяване на FFI зависимости..."

# Проверка за C++ ядро
if [ -d "../core/native/cpp" ]; then
    echo "✅ C++ ядро намерено в ../core/native/cpp"
else
    echo "⚠️ C++ ядро не е намерено - ще работи без C++ интеграция"
fi

# Проверка за Go ядро
if [ -d "../core/native/go" ]; then
    echo "✅ Go ядро намерено в ../core/native/go"
else
    echo "⚠️ Go ядро не е намерено - ще работи без Go интеграция"
fi

echo "🧪 Проверяване на Rust компилацията..."
cargo check
if [ $? -ne 0 ]; then
    echo "❌ Грешки при Rust check!"
    exit 1
fi

echo "🏗️ Компилиране в debug mode..."
cargo build
if [ $? -ne 0 ]; then
    echo "❌ Грешки при debug build!"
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

echo "🧪 Тестване на централния FFI адаптер..."

# Тест на новата архитектура
python3 -c "
try:
    import zhar_core
    print('✅ zhar_core модулът е зареден успешно')
    
    # Тест на Rust core информация
    info = zhar_core.get_rust_info()
    print(f'📊 Rust central adapter: {info}')
    
    # Тест на multi-core инициализация
    adapter = zhar_core.initialize_multi_core()
    print(f'� Multi-core adapter създаден: {type(adapter).__name__}')
    
    # Тест на core status
    active_cores = adapter.get_active_cores()
    print(f'🖥️ Активни ядра: {active_cores}')
    
    # Тест на централизирано изпълнение
    test_operations = [
        ('vm_create', 'test_vm_data'),
        ('memory_manage', 'shared_memory_test'),
        ('math_heavy', 'matrix_operations'),
        ('network', 'http_server_test'),
        ('ml', 'ai_processing_test')
    ]
    
    for operation, data in test_operations:
        try:
            result = adapter.execute_operation(operation, data)
            print(f'✅ {operation}: {result[:60]}...')
        except Exception as e:
            print(f'⚠️ {operation}: {str(e)[:60]}...')
    
    # Тест на performance статистики
    try:
        stats = adapter.get_performance_stats()
        print(f'📈 Performance stats: {len(stats)} metrics')
    except Exception as e:
        print(f'⚠️ Stats error: {e}')
    
except ImportError as e:
    print(f'❌ Грешка при импортиране: {e}')
    exit(1)
except Exception as e:
    print(f'❌ Грешка при тестване: {e}')
    exit(1)
"

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 ЖАР Rust Central FFI Adapter е готов!"
    echo "🏗️ Архитектура: Rust (център) ↔ C++/Go/Python"
    echo ""
    echo "📚 Използване на централния адаптер:"
    echo "  import zhar_core"
    echo "  adapter = zhar_core.initialize_multi_core()"
    echo "  result = adapter.execute_operation('operation', 'data')"
    echo ""
    echo "🔗 FFI възможности:"
    echo "  • C++ ядро - висока производителност и системен достъп"  
    echo "  • Go ядро - паралелни услуги, сървъри и мрежа"
    echo "  • Python ядро - ML, AI и интелигентност"
    echo "  • Rust ядро - централна безопасност и памет"
    echo ""
    echo "🛡️ Безопасност: Rust гарантира memory safety между всички ядра"
else
    echo "❌ Тестването неуспешно!"
    exit 1
fi