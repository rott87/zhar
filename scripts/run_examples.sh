#!/bin/bash
# Изпълнява всички примери през определено ядро
# Usage: ./scripts/run_examples.sh <python|rust|native>

set -e

CORE=$1

if [ -z "$CORE" ]; then
    echo "Usage: $0 <python|rust|native>"
    echo ""
    echo "Examples:"
    echo "  $0 python   # Run all examples with Python core"
    echo "  $0 rust     # Run all examples with Rust core"
    echo "  $0 native   # Run all examples with Native (C++) core"
    exit 1
fi

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Counters
TOTAL=0
PASSED=0
FAILED=0

echo -e "${BLUE}🚀 Running examples with ${CORE} core...${NC}"
echo ""

# Find all .zhar files in examples/ directory
find examples/ -name "*.zhar" | sort | while read file; do
    TOTAL=$((TOTAL + 1))
    echo -n "Running: ${file} ... "
    
    case $CORE in
        python)
            # Python core (using zhar CLI)
            if zhar run "$file" > /tmp/zhar_output.txt 2>&1; then
                echo -e "${GREEN}✅ OK${NC}"
                PASSED=$((PASSED + 1))
            else
                echo -e "${RED}❌ FAIL${NC}"
                echo -e "${YELLOW}Error output:${NC}"
                cat /tmp/zhar_output.txt | head -10
                FAILED=$((FAILED + 1))
            fi
            ;;
        rust)
            # Rust core
            if [ -f "rust_core/target/release/zhar_core" ] || [ -f "rust_core/target/debug/zhar_core" ]; then
                if cd rust_core && cargo run --release -- "../$file" > /tmp/zhar_output.txt 2>&1; then
                    cd ..
                    echo -e "${GREEN}✅ OK${NC}"
                    PASSED=$((PASSED + 1))
                else
                    cd ..
                    echo -e "${RED}❌ FAIL${NC}"
                    echo -e "${YELLOW}Error output:${NC}"
                    cat /tmp/zhar_output.txt | head -5
                    FAILED=$((FAILED + 1))
                fi
            else
                echo -e "${YELLOW}⚠️  SKIP (Rust core not built)${NC}"
            fi
            ;;
        native)
            # Native (C++) core
            if [ -f "build/zhar_cpp_core" ] || [ -f "core/native/cpp/build/zhar_cpp_core" ]; then
                if ./build/zhar_cpp_core "$file" > /tmp/zhar_output.txt 2>&1; then
                    echo -e "${GREEN}✅ OK${NC}"
                    PASSED=$((PASSED + 1))
                else
                    echo -e "${RED}❌ FAIL${NC}"
                    echo -e "${YELLOW}Error output:${NC}"
                    cat /tmp/zhar_output.txt | head -5
                    FAILED=$((FAILED + 1))
                fi
            else
                echo -e "${YELLOW}⚠️  SKIP (Native core not built)${NC}"
            fi
            ;;
        *)
            echo -e "${RED}❌ Unknown core: ${CORE}${NC}"
            exit 1
            ;;
    esac
done

echo ""
echo -e "${BLUE}📊 Summary:${NC}"
echo -e "  Total: ${TOTAL}"
echo -e "  ${GREEN}Passed: ${PASSED}${NC}"
echo -e "  ${RED}Failed: ${FAILED}${NC}"

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All examples passed!${NC}"
    exit 0
else
    echo -e "${RED}❌ Some examples failed${NC}"
    exit 1
fi

