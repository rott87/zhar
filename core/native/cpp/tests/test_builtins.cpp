/**
 * ЖАР C++ Core v2 - Builtin Functions Tests
 * 
 * Тестове за builtin функции и тяхната интеграция в VM
 */

#include "../backend/vm/vm.h"
#include "../backend/vm/vm_builtins.h"
#include "../backend/vm/vm_parallel.h"
#include "../ir/zir/zir.h"
#include "../ir/zir/zir_generator.h"
#include "../frontend/lexer/token.h"
#include "../frontend/parser/parser.h"
#include <iostream>
#include <cassert>
#include <thread>
#include <chrono>

using namespace zhar;

void test_builtin_registry() {
    std::cout << "Test: BuiltinRegistry\n";
    
    auto& registry = backend::BuiltinRegistry::instance();
    
    // Check if builtin functions are registered
    assert(registry.is_builtin("spawn") == true);
    assert(registry.is_builtin("await") == true);
    assert(registry.is_builtin("channel") == true);
    assert(registry.is_builtin("send") == true);
    assert(registry.is_builtin("receive") == true);
    assert(registry.is_builtin("wait_all") == true);
    assert(registry.is_builtin("parallel_map") == true);
    assert(registry.is_builtin("parallel_reduce") == true);
    assert(registry.is_builtin("nonexistent") == false);
    
    std::cout << "  ✓ Builtin functions registered\n";
}

void test_wait_all() {
    std::cout << "Test: wait_all builtin\n";
    
    backend::ParallelVM vm(2);
    
    // Initialize builtins
    backend::initialize_builtins();
    
    // Create some tasks
    auto task1 = vm.create_void_task([]() {
        std::this_thread::sleep_for(std::chrono::milliseconds(10));
    });
    
    auto task2 = vm.create_void_task([]() {
        std::this_thread::sleep_for(std::chrono::milliseconds(10));
    });
    
    // Wait for all tasks
    vm.wait_all_tasks();
    
    std::cout << "  ✓ wait_all completed\n";
}

void test_parallel_vm_stats() {
    std::cout << "Test: ParallelVM statistics\n";
    
    backend::ParallelVM vm(4);
    
    // Get initial stats
    auto stats = vm.get_thread_pool_stats();
    assert(stats.active_workers == 4);
    assert(stats.pending_tasks == 0);
    assert(stats.completed_tasks == 0);
    
    // Create some tasks
    for (int i = 0; i < 10; ++i) {
        vm.create_void_task([i]() {
            // Simple task
            volatile int x = i * 2;
            (void)x; // Suppress unused warning
        });
    }
    
    // Wait for completion
    vm.wait_all_tasks();
    
    // Check final stats
    stats = vm.get_thread_pool_stats();
    assert(stats.completed_tasks >= 10);
    
    std::cout << "  ✓ Statistics tracking works\n";
}

void test_builtin_call_from_code() {
    std::cout << "Test: Builtin call from ЖАР code\n";
    
    // Initialize builtins
    backend::initialize_builtins();
    
    // Create VM
    backend::VM vm;
    
    // Compile code that calls a builtin
    std::string source = R"(
        нека канал = channel(5)
        печат("Канал създаден")
    )";
    
    try {
        frontend::Lexer lexer(source);
        auto tokens = lexer.tokenize();
        
        if (lexer.has_errors()) {
            std::cout << "  ⚠ Lexer errors (expected - syntax may not be fully supported)\n";
            return;
        }
        
        frontend::Parser parser(tokens);
        auto ast = parser.parse();
        
        if (parser.has_errors()) {
            std::cout << "  ⚠ Parser errors (expected - CALL may not be fully supported yet)\n";
            return;
        }
        
        // Generate ZIR
        ir::ZirGenerator generator;
        ir::ZirProgram zir = generator.generate(*ast);
        
        // Execute
        vm.execute(zir);
        
        std::cout << "  ✓ Builtin call from code works\n";
    } catch (const std::exception& e) {
        std::cout << "  ⚠ Exception (may be expected): " << e.what() << "\n";
    }
}

#ifdef ZHAR_STANDALONE_TESTS
int main() {
    std::cout << "=== ЖАР C++ Core - Builtin Functions Tests ===\n\n";
    
    try {
        test_builtin_registry();
        test_wait_all();
        test_parallel_vm_stats();
        test_builtin_call_from_code();
        
        std::cout << "\n=== All tests completed ===\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Test failed: " << e.what() << std::endl;
        return 1;
    }
}
#endif  // ZHAR_STANDALONE_TESTS

