#!/bin/bash

# ЖАР Rust Central FFI Adapter Build Script v2.1.0
# Автор: ЖАР Dev Team

set -e  # Спиране при грешка

echo "🔧 ЖАР Rust Central FFI Adapter Build System"
echo "============================================="

# Цветове за по-добър UX
RED='\033[0;31m'
GREEN='\033[0;32m'  
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Проверка дали Rust е инсталиран
if ! command -v rustc &> /dev/null; then
    echo -e "${RED}❌ Rust не е намерен. Моля, инсталирайте Rust от https://rustup.rs/${NC}"
    exit 1
fi

echo -e "${BLUE}🦀 Rust версия: $(rustc --version)${NC}"

# Влизане в Rust директорията
cd rust_core || {
    echo -e "${RED}❌ Директорията rust_core не съществува${NC}"
    exit 1
}

# Почистване на предишен build
echo -e "${YELLOW}🧹 Почистване на предишен build...${NC}"
cargo clean

# Компилиране в debug режим
echo -e "${YELLOW}⚙️  Компилиране на ЖАР Central FFI Adapter...${NC}"
if cargo build; then
    echo -e "${GREEN}✅ Компилацията завърши успешно!${NC}"
else
    echo -e "${RED}❌ Грешка при компилация${NC}"
    exit 1
fi

# Създаване на символна връзка за Python
echo -e "${YELLOW}🔗 Създаване на Python модул връзка...${NC}"
cd target/debug
if [ -f "libzhar_core.so" ]; then
    ln -sf libzhar_core.so zhar_core.so
    echo -e "${GREEN}✅ Python модул zhar_core.so създаден${NC}"
elif [ -f "libzhar_core.dylib" ]; then
    # macOS
    ln -sf libzhar_core.dylib zhar_core.so
    echo -e "${GREEN}✅ Python модул zhar_core.so създаден (macOS)${NC}"
elif [ -f "zhar_core.dll" ]; then
    # Windows
    echo -e "${GREEN}✅ Python модул zhar_core.dll намерен (Windows)${NC}"
else
    echo -e "${RED}❌ Compiled библиотека не е намерена${NC}"
    exit 1
fi

cd ../..

# Тестване на модула
echo -e "${YELLOW}🧪 Тестване на ЖАР FFI адаптер...${NC}"
cd ..
if python3 -c "
import sys
sys.path.insert(0, 'rust_core/target/debug')
try:
    import zhar_core
    print('✅ Модулът се зарежда успешно')
    print(f'Версия: {zhar_core.version()}')
    
    adapter = zhar_core.create_adapter()
    print('✅ FFI адаптер създаден успешно')
    
    adapter.initialize_cpp()
    adapter.initialize_go()
    adapter.initialize_python()
    print('✅ Всички ядра инициализирани')
    
    print('✅ ЖАР Central FFI Adapter работи перфектно! 🎉')
except Exception as e:
    print(f'❌ Грешка при тестване: {e}')
    exit(1)
"; then
    echo -e "${GREEN}🎉 Build и тестване завършиха успешно!${NC}"
    echo -e "${GREEN}🚀 ЖАР Central FFI Adapter е готов за използване!${NC}"
    echo ""
    echo -e "${BLUE}📋 Как да използвате:${NC}"
    echo "   import sys"
    echo "   sys.path.insert(0, 'rust_core/target/debug')" 
    echo "   import zhar_core"
    echo "   adapter = zhar_core.create_adapter()"
else
    echo -e "${RED}❌ Тестването на модула неуспешно${NC}"
    exit 1
fi