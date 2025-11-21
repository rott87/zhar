#!/bin/bash
# Build script за новата Go core архитектура

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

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
    print_error "Go не е инсталиран. Моля инсталирайте Go 1.21 или по-нова версия."
    exit 1
fi

GO_VERSION=$(go version | grep -oE 'go[0-9]+\.[0-9]+' | sed 's/go//')
print_status "Go версия: $GO_VERSION"

# Initialize go.mod if needed
if [ ! -f "go.mod" ]; then
    print_status "Инициализиране на go.mod..."
    go mod init github.com/zhar-lang/zhar/core/native/go/core_go 2>/dev/null || true
fi

# Build all packages
print_status "Компилиране на всички пакети..."
if go build ./...; then
    print_status "Build успешен!"
else
    print_error "Build се провали!"
    exit 1
fi

# Run tests if requested
if [ "$1" == "--test" ] || [ "$1" == "-t" ]; then
    print_status "Стартиране на тестове..."
    if go test ./... -v; then
        print_status "Тестовете преминаха успешно!"
    else
        print_warning "Някои тестове се провалиха"
    fi
fi

# Run benchmarks if requested
if [ "$1" == "--bench" ] || [ "$1" == "-b" ] || [ "$2" == "--bench" ]; then
    print_status "Стартиране на benchmarks..."
    go test -bench=. -benchmem ./...
fi

# Format code
if [ "$1" == "--fmt" ] || [ "$1" == "-f" ]; then
    print_status "Форматиране на кода..."
    go fmt ./...
fi

# Lint check
if command -v golangci-lint &> /dev/null; then
    if [ "$1" == "--lint" ] || [ "$1" == "-l" ]; then
        print_status "Проверка на код качество..."
        golangci-lint run ./...
    fi
fi

print_status "Готово!"

