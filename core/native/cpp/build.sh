#!/bin/bash

# Zhar C++ Core Build Script  
# Builds both standalone test and Python extension

set -e  # Exit on any error

echo "Building Zhar C++ Core..."

# Get the directory of this script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Create build directory
echo "Creating build directory..."
mkdir -p build
cd build

# Configure with CMake
echo "Configuring with CMake..."
cmake .. -DCMAKE_BUILD_TYPE=Release

# Build
echo "Building..."
make -j"$(nproc)"

echo "Build completed!"

# Test standalone version
if [ -f "./zhar_test" ]; then
    echo ""
    echo "Running standalone tests..."
    echo "================================"
    ./zhar_test
    echo "================================"
    echo "Standalone tests completed!"
fi

# Check Python extension
if [ -f "./zhar_core.so" ]; then
    echo ""
    echo "Python extension built successfully: zhar_core.so"
    echo "File size: $(du -h zhar_core.so | cut -f1)"
    echo "Dependencies:"
    ldd zhar_core.so | head -5
    echo ""
    echo "To test the Python extension, run:"
    echo "  python3 -c \"import sys; sys.path.insert(0, '$SCRIPT_DIR/build'); import zhar_core; print('Python extension loaded successfully')\""
fi

echo ""
echo "Zhar C++ Core build complete!"
echo "Build directory: $SCRIPT_DIR/build"