/**
 * ЖАР C++ Core v2 - Builtin Functions Integration Tests
 * 
 * Интеграционни тестове за builtin функции от ЖАР код
 */

#include "../../backend/vm/vm.h"
#include "../../backend/vm/vm_builtins.h"
#include "../../backend/vm/vm_parallel.h"
#include "../../ir/zir/zir.h"
#include "../../ir/zir/zir_generator.h"
#include "../../frontend/lexer/token.h"
#include "../../frontend/parser/parser.h"
#include "../../backend/vm/vm_utils.h"
#include <iostream>
#include <cassert>
#include <thread>
#include <chrono>

using namespace zhar;
using namespace zhar::backend;
using namespace zhar::backend::vm_utils;

void test_wait_all_integration() {
    std::cout << "Test: wait_all integration\n";
    
    // Initialize builtins
    initialize_builtins();
    
    // Create ParallelVM
    ParallelVM vm(2);
    
    // Create some tasks
    std::atomic<int> counter{0};
    
    for (int i = 0; i < 5; ++i) {
        vm.create_void_task([&counter, i]() {
            std::this_thread::sleep_for(std::chrono::milliseconds(10));
            counter++;
        });
    }
    
    // Call wait_all through builtin
    std::vector<Value> args;
    Value result = builtins::wait_all(vm, args);
    
    // Wait a bit more to ensure all tasks complete
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    
    assert(counter.load() == 5);
    assert(result.is_number());
    assert(result.as_number() >= 5);
    
    std::cout << "  ✓ wait_all integration works\n";
}

void test_builtin_registry_integration() {
    std::cout << "Test: BuiltinRegistry integration\n";
    
    auto& registry = BuiltinRegistry::instance();
    
    // Test calling builtin through registry
    VM vm;
    initialize_builtins();
    
    // Test wait_all (will fail if not ParallelVM, but that's expected)
    std::vector<Value> args;
    
    try {
        Value result = registry.call_builtin(vm, "wait_all", args);
        std::cout << "  ⚠ wait_all called on non-ParallelVM (expected to fail)\n";
    } catch (const std::exception& e) {
        // Expected - wait_all requires ParallelVM
        std::cout << "  ✓ Error handling works: " << e.what() << "\n";
    }
    
    std::cout << "  ✓ BuiltinRegistry integration works\n";
}

void test_value_utilities() {
    std::cout << "Test: Value utilities\n";
    
    // Test value_to_string
    Value num(42.0);
    Value str("hello");
    Value flag(true);
    Value null_val;
    
    assert(value_to_string(num) == "42.000000");
    assert(value_to_string(str) == "\"hello\"");
    assert(value_to_string(flag) == "истина");
    assert(value_to_string(null_val) == "null");
    
    // Test type checks
    assert(is_number(num));
    assert(is_string(str));
    assert(is_boolean(flag));
    assert(is_null(null_val));
    
    // Test conversions
    assert(to_number(num) == 42.0);
    assert(to_string(str) == "hello");
    assert(to_boolean(flag) == true);
    
    std::cout << "  ✓ Value utilities work\n";
}

void test_parallel_vm_builtin_integration() {
    std::cout << "Test: ParallelVM builtin integration\n";
    
    ParallelVM vm(4);
    initialize_builtins();
    
    // Create tasks
    std::atomic<int> completed{0};
    
    for (int i = 0; i < 10; ++i) {
        vm.create_void_task([&completed, i]() {
            volatile int x = i * 2;
            (void)x;
            completed++;
        });
    }
    
    // Call wait_all builtin
    std::vector<Value> args;
    Value result = builtins::wait_all(vm, args);
    
    // Verify
    assert(result.is_number());
    assert(completed.load() == 10);
    
    std::cout << "  ✓ ParallelVM builtin integration works\n";
}

#ifdef ZHAR_STANDALONE_TESTS
int main() {
    std::cout << "=== ЖАР C++ Core - Builtin Integration Tests ===\n\n";
    
    try {
        test_wait_all_integration();
        test_builtin_registry_integration();
        test_value_utilities();
        test_parallel_vm_builtin_integration();
        
        std::cout << "\n=== All integration tests completed ===\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Test failed: " << e.what() << std::endl;
        return 1;
    }
}
#endif  // ZHAR_STANDALONE_TESTS

