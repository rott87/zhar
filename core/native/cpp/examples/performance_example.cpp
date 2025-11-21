/**
 * ЖАР C++ Core v2 - Performance Example
 * 
 * Пример за използване на performance profiling и оптимизации
 */

#include "../backend/vm/vm.h"
#include "../backend/vm/vm_parallel.h"
#include "../backend/vm/vm_perf.h"
#include "../backend/vm/vm_helpers.h"
#include "../ffi/cpp_wrapper.h"
#include <iostream>
#include <chrono>
#include <vector>

using namespace zhar;
using namespace zhar::backend;
using namespace zhar::backend::vm_helpers;

void demonstrate_profiling() {
    std::cout << "=== Performance Profiling Demo ===\n\n";
    
    // Create VM with profiling enabled
    auto vm = create_vm(false, true);
    
    // Create profiler
    VMPerformanceProfiler profiler;
    profiler.start();
    
    // Simulate some work
    for (int i = 0; i < 1000; ++i) {
        profiler.increment_instructions();
        if (i % 100 == 0) {
            profiler.increment_function_calls();
        }
        profiler.increment_stack_ops();
    }
    
    profiler.stop();
    
    // Display statistics
    std::cout << profiler.format_stats() << std::endl;
}

void demonstrate_value_pool() {
    std::cout << "\n=== Value Pool Demo ===\n\n";
    
    ValuePool pool;
    
    // Acquire values from pool
    std::vector<Value> values;
    for (int i = 0; i < 10; ++i) {
        values.push_back(pool.acquire());
        values.back() = Value(static_cast<double>(i));
    }
    
    std::cout << "Acquired " << pool.total_acquired() << " values\n";
    
    // Release values back to pool
    for (auto& val : values) {
        pool.release(val);
    }
    
    std::cout << "Released " << pool.total_released() << " values\n";
    std::cout << "Pool size: " << pool.pool_size() << "\n";
}

void demonstrate_variable_cache() {
    std::cout << "\n=== Variable Cache Demo ===\n\n";
    
    VariableCache cache(10);
    VM vm;
    
    // Set some variables
    vm.set_variable("x", Value(10.0));
    vm.set_variable("y", Value(20.0));
    vm.set_variable("z", Value(30.0));
    
    // Cache variables
    Value val;
    vm.get_variable("x");
    cache.put("x", vm.get_variable("x"));
    
    vm.get_variable("y");
    cache.put("y", vm.get_variable("y"));
    
    // Access from cache
    if (cache.get("x", val)) {
        std::cout << "Cache hit for 'x': " << val.as_number() << "\n";
    }
    
    if (cache.get("y", val)) {
        std::cout << "Cache hit for 'y': " << val.as_number() << "\n";
    }
    
    // Cache statistics
    std::cout << "Cache hits: " << cache.hits() << "\n";
    std::cout << "Cache misses: " << cache.misses() << "\n";
    std::cout << "Hit rate: " << (cache.hit_rate() * 100) << "%\n";
}

void demonstrate_stack_preallocation() {
    std::cout << "\n=== Stack Pre-allocation Demo ===\n\n";
    
    backend::VM vm;
    
    // Stack is pre-allocated in VM constructor (1024 elements)
    std::cout << "Stack is pre-allocated in VM constructor\n";
    
    // Push some values
    for (int i = 0; i < 100; ++i) {
        vm.push(backend::Value(static_cast<double>(i)));
    }
    
    std::cout << "Pushed 100 values\n";
    std::cout << "Stack pre-allocation prevents reallocations!\n";
}

void demonstrate_parallel_performance() {
    std::cout << "\n=== Parallel Performance Demo ===\n\n";
    
    auto vm = create_parallel_vm(4, false, true);
    
    // Create multiple tasks
    std::atomic<int> counter{0};
    
    auto start = std::chrono::steady_clock::now();
    
    for (int i = 0; i < 100; ++i) {
        vm->create_void_task([&counter, i]() {
            volatile int x = i * 2;
            (void)x;
            counter++;
        });
    }
    
    vm->wait_all_tasks();
    
    auto end = std::chrono::steady_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end - start);
    
    std::cout << "Completed " << counter.load() << " tasks\n";
    std::cout << "Time: " << duration.count() << " ms\n";
    
    auto stats = vm->get_thread_pool_stats();
    std::cout << "Completed tasks: " << stats.completed_tasks << "\n";
}

int main() {
    std::cout << "=== ЖАР C++ Core - Performance Examples ===\n\n";
    
    try {
        demonstrate_profiling();
        demonstrate_value_pool();
        demonstrate_variable_cache();
        demonstrate_stack_preallocation();
        demonstrate_parallel_performance();
        
        std::cout << "\n=== All examples completed ===\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }
}

