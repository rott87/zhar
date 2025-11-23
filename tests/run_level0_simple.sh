#!/bin/bash
# Simple script to run Level 0 tests one by one

cd /home/ghost/zhar
REPORT_FILE="tests/LEVEL_0_RESULTS.txt"

echo "LEVEL 0 - CRITICAL TESTS" > $REPORT_FILE
echo "Started: $(date)" >> $REPORT_FILE
echo "========================================" >> $REPORT_FILE

# Function to run a test
run_test() {
    local test_file=$1
    local test_name=$2
    
    echo ""
    echo "========================================"
    echo "Running: $test_name"
    echo "File: $test_file"
    echo "========================================"
    
    if [ ! -f "$test_file" ]; then
        echo "⚠️  SKIPPED: File not found" | tee -a $REPORT_FILE
        return
    fi
    
    python -m pytest "$test_file" -v --tb=line 2>&1 | tee /tmp/test_output.txt
    
    if [ ${PIPESTATUS[0]} -eq 0 ]; then
        echo "✅ PASSED: $test_name" | tee -a $REPORT_FILE
        grep -E "(passed|failed|skipped)" /tmp/test_output.txt | tail -1 | tee -a $REPORT_FILE
    else
        echo "❌ FAILED: $test_name" | tee -a $REPORT_FILE
        grep -E "(passed|failed|skipped|ERROR|FAILED)" /tmp/test_output.txt | tail -5 | tee -a $REPORT_FILE
    fi
    echo "" >> $REPORT_FILE
}

# Golden Tests
run_test "tests/golden/test_golden_files.py" "Golden Files (Python)"
run_test "tests/golden/test_golden_files_go.py" "Golden Files (Go)"
run_test "tests/golden/test_golden_performance.py" "Golden Performance"
run_test "tests/golden/ebnf_coverage.py" "EBNF Coverage"
run_test "tests/golden/v3_acceptance_suite.py" "V3 Acceptance Suite"

# VM Tests
run_test "tests/test_vm.py" "VM Basic"
run_test "tests/test_vm_memory.py" "VM Memory"
run_test "tests/test_vm_memory_advanced.py" "VM Memory Advanced"
run_test "tests/test_vm_tracing.py" "VM Tracing"
run_test "tests/performance/test_vm_performance.py" "VM Performance"

# Basic Tests
run_test "tests/test_quickstart.py" "Quickstart"
run_test "tests/test_modules_basic.py" "Modules Basic"
run_test "tests/test_performance_basic.py" "Performance Basic"
run_test "tests/test_mathematics_simple.py" "Mathematics Simple"
run_test "tests/test_algebra_simple.py" "Algebra Simple"
run_test "tests/test_1_9_edge_cases_simple.py" "Edge Cases Simple"

# Type Inference
run_test "tests/type_inference/test_function_inference.py" "Type Inference Function"
run_test "tests/type_inference/test_type_inference_errors.py" "Type Inference Errors"

# IR Tests
run_test "tests/ir/test_ir_function_registration.py" "IR Function Registration"

# Execution Modes
run_test "tests/test_execution_modes.py" "Execution Modes"

# LSP Tests
run_test "tests/lsp/test_unknown_construct_validation.py" "LSP Unknown Construct"
run_test "tests/lsp/test_lsp_integration.py" "LSP Integration"

# Syntax Tests
run_test "tests/syntax/tokens/test_lexer.py" "Lexer"
run_test "tests/syntax/tokens/test_parser.py" "Parser"

# Semantic Tests
run_test "tests/semantic/test_semantic_check.py" "Semantic Check"

echo ""
echo "========================================"
echo "Finished: $(date)" >> $REPORT_FILE
echo "Full report: $REPORT_FILE"
echo "========================================"

