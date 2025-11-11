#!/bin/bash
# Build скрипт за независима компилация на stdlib
#
# Използване:
#   ./build_standalone.sh [abi-version] [features]
#
# Примери:
#   ./build_standalone.sh v1
#   ./build_standalone.sh v1 full
#   ./build_standalone.sh v2 net,crypto

set -e

ABI_VERSION="${1:-v1}"
FEATURES="${2:-}"

echo "🔨 Компилиране на stdlib като standalone..."
echo "   ABI версия: $ABI_VERSION"
echo "   Features: ${FEATURES:-default}"

cd "$(dirname "$0")/stdlib"

# Изграждане на feature flags
FEATURE_FLAGS="abi-$ABI_VERSION"
if [ -n "$FEATURES" ]; then
    FEATURE_FLAGS="$FEATURE_FLAGS,$FEATURES"
fi

echo "   Feature flags: $FEATURE_FLAGS"

# Компилация
cargo build --release --features "$FEATURE_FLAGS"

echo "✅ Компилацията завърши успешно!"
echo "   Резултат: target/release/libzhar_stdlib.a"
echo "   ABI версия: $ABI_VERSION"

