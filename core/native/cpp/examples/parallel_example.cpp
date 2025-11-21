/**
 * ЖАР C++ Core v2 - Parallel Execution Example
 * 
 * Пример за използване на ParallelEngine за паралелно изпълнение
 */

#include "../ffi/cpp_wrapper.h"
#include <iostream>
#include <chrono>

int main() {
    using namespace zhar;
    
    std::cout << "=== ЖАР C++ Core - Parallel Execution Example ===\n\n";
    
    // Create parallel engine with 4 workers
    ParallelEngine engine(4);
    
    // Example 1: Basic evaluation
    std::cout << "1. Basic evaluation:\n";
    auto result = engine.eval("печат(42)");
    if (result.has_value()) {
        std::cout << "   Result: " << result->to_string() << "\n";
    } else {
        std::cout << "   Error: " << result.error() << "\n";
    }
    
    // Example 2: Set global variable
    std::cout << "\n2. Set global variable:\n";
    engine.set_global("x", Value(100.0));
    auto x_result = engine.eval("x");
    if (x_result.has_value()) {
        std::cout << "   x = " << x_result->as_number() << "\n";
    }
    
    // Example 3: Thread pool statistics
    std::cout << "\n3. Thread pool statistics:\n";
    auto stats = engine.get_stats();
    std::cout << "   Active workers: " << stats.active_workers << "\n";
    std::cout << "   Pending tasks: " << stats.pending_tasks << "\n";
    std::cout << "   Completed tasks: " << stats.completed_tasks << "\n";
    
    // Example 4: Module compilation
    std::cout << "\n4. Module compilation:\n";
    auto module_result = Module::compile("печат(123)");
    if (module_result.has_value()) {
        std::cout << "   Module compiled successfully\n";
        auto exec_result = module_result->execute();
        if (exec_result.has_value()) {
            std::cout << "   Execution result: " << exec_result->to_string() << "\n";
        }
    } else {
        std::cout << "   Compilation error: " << module_result.error() << "\n";
    }
    
    // Example 5: Wait for all tasks
    std::cout << "\n5. Wait for all tasks:\n";
    engine.wait_all_tasks();
    std::cout << "   All tasks completed\n";
    
    std::cout << "\n=== Example completed ===\n";
    return 0;
}

