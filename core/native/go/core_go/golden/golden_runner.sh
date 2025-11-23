#!/bin/bash
# Golden test runner за Go ядрото

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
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

print_status "Стартиране на golden тестове за Go ядрото..."

# Run golden tests
if go test ./golden -v; then
    print_status "Golden тестовете преминаха успешно!"
else
    print_error "Golden тестовете се провалиха!"
    exit 1
fi

# Run performance tests
print_status "Стартиране на performance тестове..."
if go test ./golden -v -run TestGoldenTestPerformance; then
    print_status "Performance тестовете преминаха успешно!"
else
    print_warning "Performance тестовете имат проблеми"
fi

print_status "Готово!"





