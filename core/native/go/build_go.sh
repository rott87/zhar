#!/bin/bash

# ЖАР 2.1.0 - Стабилизирано Go ядро build скрипт
# Оптимизиран build процес за production

set -e

echo "Компилиране на стабилизираното Go ядро за ЖАР 2.1.0..."

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check Go installation
if ! command -v go &> /dev/null; then
    print_error "Go не е инсталиран. Моля инсталирайте Go 1.19 или по-нова версия."
    exit 1
fi

GO_VERSION=$(go version | grep -oE 'go[0-9]+\.[0-9]+' | sed 's/go//')
print_status "Go версия: $GO_VERSION"

# Clean previous builds
print_status "Почистване на предишни builds..."
rm -f libzhar_go_kernels.so libzhar_go_kernels.h libzhar_go_kernels_debug.so

# Backup original if exists
if [ -f "kernels_original.go" ]; then
    print_warning "Използвам backup версия на оригиналния kernels.go"
fi

# Production build
print_status "Компилиране за production..."
go build -buildmode=c-shared -ldflags="-s -w" -o libzhar_go_kernels.so kernels.go

if [ $? -eq 0 ]; then
    print_status "Production build успешен!"
    
    # Check library size
    LIB_SIZE=$(du -h libzhar_go_kernels.so | cut -f1)
    print_status "Размер на библиотеката: $LIB_SIZE"
    
    # Check symbols
    if command -v nm &> /dev/null; then
        SYMBOL_COUNT=$(nm -D libzhar_go_kernels.so | grep ZharZharZhar | wc -l)
        print_status "Експортирани функции: $SYMBOL_COUNT"
    fi
else
    print_error "Production build се провали!"
    exit 1
fi

# Optional debug build
if [ "$1" == "--debug" ] || [ "$1" == "-d" ]; then
    print_status "Компилиране за debug..."
    go build -buildmode=c-shared -gcflags="-N -l" -o libzhar_go_kernels_debug.so kernels.go
    
    if [ $? -eq 0 ]; then
        DEBUG_SIZE=$(du -h libzhar_go_kernels_debug.so | cut -f1)
        print_status "Debug build успешен! Размер: $DEBUG_SIZE"
    else
        print_warning "Debug build се провали, но production e готов"
    fi
fi

# Run basic tests
if [ "$1" == "--test" ] || [ "$2" == "--test" ]; then
    print_status "Стартиране на comprehensive тестове..."
    
    # Check if pytest is available
    if command -v pytest &> /dev/null; then
        export ZHAR_NATIVE=go
        if pytest test_go_core.py test_go_integration.py -v --tb=short; then
            print_status "Comprehensive тестовете преминаха успешно!"
        else
            print_warning "Някои тестове се провалиха, но библиотеката е компилирана"
        fi
    else
        # Fallback to old tests if pytest is not available
        print_warning "pytest не е наличен, използвам стари тестове..."
        cd ..
        if ZHAR_NATIVE=go python3 test_go_backend.py 2>/dev/null; then
            print_status "Базовите тестове преминаха успешно!"
        else
            print_warning "Базовите тестове не са налични"
        fi
        
        if cd go && python3 safe_test.py 2>/dev/null; then
            print_status "Разширените тестове преминаха успешно!"
        else
            print_warning "Разширените тестове имат проблеми"
        fi
        cd "$SCRIPT_DIR"
    fi
fi

# Performance benchmark
if [ "$1" == "--benchmark" ] || [ "$2" == "--benchmark" ] || [ "$3" == "--benchmark" ]; then
    print_status "Стартиране на performance benchmark..."
    cd ..
    if make benchmark 2>/dev/null; then
        print_status "Benchmark завършен!"
    else
        print_warning "Benchmark не можа да бъде изпълнен"
    fi
    cd "$SCRIPT_DIR"
fi

# Installation check
print_status "Проверка за инсталация..."
if [ -f "libzhar_go_kernels.so" ] && [ -f "libzhar_go_kernels.h" ]; then
    print_status "Всички файлове са налични:"
    ls -la libzhar_go_kernels.*
    
    # Check for dependencies
    if command -v ldd &> /dev/null; then
        print_status "Зависимости на библиотеката:"
        ldd libzhar_go_kernels.so | head -5
    fi
    
    echo ""
    print_status "================================="
    print_status "Go ядрото е готово за production!"
    print_status "================================="
    echo ""
    echo "За да използвате:"
    echo "  export ZHAR_NATIVE=go"
    echo "  python3 -c \"from ffi import *; print('Backend:', BACKEND)\""
    echo ""
    echo "За тестване:"
    echo "  ./build_go.sh --test"
    echo ""
    echo "За benchmark:"
    echo "  ./build_go.sh --benchmark"
    echo ""
else
    print_error "Липсват файлове след компилация!"
    exit 1
fi