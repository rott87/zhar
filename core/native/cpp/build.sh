#!/bin/bash
# ЖАР C++ Core v2 - Build Script

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

BUILD_TYPE="${1:-Release}"
ENABLE_OPENMP="${ZHAR_ENABLE_OPENMP:-ON}"
ENABLE_TESTS="${ZHAR_ENABLE_TESTS:-ON}"
ENABLE_SANITIZERS="${ZHAR_ENABLE_SANITIZERS:-OFF}"

echo "=== ЖАР C++ Core v2 Build ==="
echo "Build type: $BUILD_TYPE"
echo "OpenMP: $ENABLE_OPENMP"
echo "Tests: $ENABLE_TESTS"
echo "Sanitizers: $ENABLE_SANITIZERS"
echo "=============================="

# Create build directory
BUILD_DIR="build-$BUILD_TYPE"
mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

# Configure
cmake .. \
    -DCMAKE_BUILD_TYPE="$BUILD_TYPE" \
    -DZHAR_ENABLE_OPENMP="$ENABLE_OPENMP" \
    -DZHAR_ENABLE_TESTS="$ENABLE_TESTS" \
    -DZHAR_ENABLE_SANITIZERS="$ENABLE_SANITIZERS"

# Build
echo ""
echo "Building..."
cmake --build . -j$(nproc)

# Run tests if enabled
if [ "$ENABLE_TESTS" = "ON" ] && [ -f "./zhar_cpp_core_tests" ]; then
    echo ""
    echo "Running tests..."
    ctest --output-on-failure -V || ./zhar_cpp_core_tests
fi

# Show result
echo ""
echo "=== Build Complete ==="
if [ -f "./libzhar_cpp_core.so" ]; then
    echo "✓ Library: $BUILD_DIR/libzhar_cpp_core.so"
    file ./libzhar_cpp_core.so
    echo ""
    echo "To use in Python:"
    echo "  export LD_LIBRARY_PATH=$SCRIPT_DIR/$BUILD_DIR:\$LD_LIBRARY_PATH"
    echo "  python3 -c 'from core.bridges import cpp_bridge; print(cpp_bridge.version())'"
else
    echo "✗ Library not found!"
    exit 1
fi
