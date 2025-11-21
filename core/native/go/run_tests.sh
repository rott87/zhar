#!/bin/bash
# Comprehensive test runner за Go ядрото на ЖАР

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if Go backend is built
if [ ! -f "libzhar_go_kernels.so" ]; then
    print_warning "Go библиотеката не е компилирана!"
    print_info "Компилиране на Go ядрото..."
    ./build_go.sh
fi

# Check if pytest is available
if ! command -v pytest &> /dev/null; then
    print_error "pytest не е инсталиран!"
    print_info "Инсталирайте с: pip install pytest"
    exit 1
fi

# Set environment variable to use Go backend
export ZHAR_NATIVE=go

print_header "ТЕСТВАНЕ НА GO ЯДРОТО НА ЖАР"
echo ""

# Run basic tests
print_info "1. Базови тестове..."
if pytest test_go_core.py::TestGoCoreBasic -v --tb=short; then
    print_success "Базовите тестове преминаха"
else
    print_error "Базовите тестове се провалиха"
    exit 1
fi

echo ""

# Run matrix operation tests
print_info "2. Тестове за матрични операции..."
if pytest test_go_core.py::TestMatrixOperations -v --tb=short; then
    print_success "Тестовете за матрични операции преминаха"
else
    print_error "Тестовете за матрични операции се провалиха"
    exit 1
fi

echo ""

# Run activation function tests
print_info "3. Тестове за activation функции..."
if pytest test_go_core.py::TestActivationFunctions -v --tb=short; then
    print_success "Тестовете за activation функции преминаха"
else
    print_error "Тестовете за activation функции се провалиха"
    exit 1
fi

echo ""

# Run ML function tests
print_info "4. Тестове за ML функции..."
if pytest test_go_core.py::TestMLFunctions -v --tb=short; then
    print_success "Тестовете за ML функции преминаха"
else
    print_warning "Някои ML тестове се провалиха (може да са experimental)"
fi

echo ""

# Run utility function tests
print_info "5. Тестове за utility функции..."
if pytest test_go_core.py::TestUtilityFunctions -v --tb=short; then
    print_success "Тестовете за utility функции преминаха"
else
    print_warning "Някои utility тестове се провалиха"
fi

echo ""

# Run error handling tests
print_info "6. Тестове за error handling..."
if pytest test_go_core.py::TestErrorHandling -v --tb=short; then
    print_success "Тестовете за error handling преминаха"
else
    print_error "Тестовете за error handling се провалиха"
    exit 1
fi

echo ""

# Run integration tests
print_info "7. Integration тестове..."
if pytest test_go_integration.py -v --tb=short; then
    print_success "Integration тестовете преминаха"
else
    print_error "Integration тестовете се провалиха"
    exit 1
fi

echo ""

# Optional: Run performance tests
if [ "$1" == "--perf" ] || [ "$1" == "-p" ]; then
    print_info "8. Performance тестове (бавни)..."
    pytest test_go_core.py::TestPerformance -v --tb=short -m slow
fi

echo ""
print_header "РЕЗЮМЕ"

# Run all tests and get summary
TOTAL=$(pytest test_go_core.py test_go_integration.py --co -q 2>/dev/null | wc -l)
PASSED=$(pytest test_go_core.py test_go_integration.py -v --tb=no -q 2>&1 | grep -c "PASSED" || echo "0")

print_info "Общо тестове: $TOTAL"
print_info "Успешни: $PASSED"

if [ "$PASSED" -eq "$TOTAL" ]; then
    print_success "Всички тестове преминаха успешно! 🎉"
    exit 0
else
    print_warning "Някои тестове се провалиха"
    exit 1
fi

