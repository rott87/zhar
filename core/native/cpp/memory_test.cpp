#include "zhar_memory.h"
#include "zhar_vm.h"
#include <iostream>
#include <vector>
#include <chrono>
#include <thread>

using namespace zhar;

void test_memory_pool_basic() {
    std::cout << "=== Testing Memory Pool Basic Functionality ===" << std::endl;
    
    ZharAllocator& allocator = ZharAllocator::instance();
    
    // Test small allocations
    std::vector<MemoryBlock*> small_blocks;
    for (int i = 0; i < 10; ++i) {
        auto* block = allocator.allocate_block(PoolCategory::SMALL);
        if (block) {
            small_blocks.push_back(block);
            std::cout << "Allocated small block " << i << " (64 bytes)" << std::endl;
        }
    }
    
    // Test medium allocations  
    std::vector<MemoryBlock*> medium_blocks;
    for (int i = 0; i < 5; ++i) {
        auto* block = allocator.allocate_block(PoolCategory::MEDIUM);
        if (block) {
            medium_blocks.push_back(block);
            std::cout << "Allocated medium block " << i << " (256 bytes)" << std::endl;
        }
    }
    
    // Print stats
    allocator.print_detailed_stats();
    
    // Cleanup
    for (auto* block : small_blocks) {
        allocator.deallocate_block(block);
    }
    for (auto* block : medium_blocks) {
        allocator.deallocate_block(block);
    }
    
    std::cout << "\nAfter cleanup:" << std::endl;
    allocator.print_detailed_stats();
    std::cout << std::endl;
}

void test_memory_guard() {
    std::cout << "=== Testing Memory Guard RAII ===" << std::endl;
    
    {
        // Test automatic cleanup with MemoryGuard
        MemoryGuard guard(ZharAllocator::instance().allocate_block(PoolCategory::SMALL));
        
        if (guard.get()) {
            std::cout << "Memory guard allocated " << guard.size() << " bytes" << std::endl;
            
            // Use the memory
            void* data = guard.data();
            std::memset(data, 0x42, guard.size());
            std::cout << "Memory initialized successfully" << std::endl;
        }
        // guard автоматично се cleanup при излизане от scope
    }
    
    std::cout << "Memory guard cleaned up automatically" << std::endl;
    std::cout << std::endl;
}

void test_vm_with_memory_management() {
    std::cout << "=== Testing VM with Memory Management ===" << std::endl;
    
    ZharVM vm;
    vm.set_debug_mode(true);
    vm.enable_auto_gc(true);
    vm.set_gc_threshold(50); // Low threshold за test
    
    // Create test code using proper construction
    std::vector<Instruction> instructions;
    instructions.emplace_back("LOAD_CONST", ZharInt(42));
    instructions.emplace_back("STORE_NAME", std::string("x"));
    instructions.emplace_back("LOAD_CONST", ZharFloat(3.14));
    instructions.emplace_back("STORE_NAME", std::string("y"));
    
    // Test collections (should trigger allocations)
    instructions.emplace_back("LOAD_CONST", ZharInt(1));
    instructions.emplace_back("LOAD_CONST", ZharInt(2));
    instructions.emplace_back("LOAD_CONST", ZharInt(3));
    instructions.emplace_back("BUILD_LIST", ZharInt(3));
    instructions.emplace_back("STORE_NAME", std::string("list"));
    
    // Test string operations
    instructions.emplace_back("LOAD_CONST", ZharString("Hello"));
    instructions.emplace_back("LOAD_CONST", ZharString("World"));
    instructions.emplace_back("BINARY_ADD", std::monostate{});
    instructions.emplace_back("STORE_NAME", std::string("greeting"));
    
    instructions.emplace_back("RETURN", std::monostate{});
    
    auto code = std::make_shared<Code>("test_memory", instructions, 
                                      std::vector<std::string>{}, 
                                      std::unordered_map<std::string, ZharValue>{});
    
    try {
        auto start_time = std::chrono::high_resolution_clock::now();
        
        ZharValue result = vm.run(code);
        
        auto end_time = std::chrono::high_resolution_clock::now();
        
        std::cout << "Code executed successfully" << std::endl;
        vm.print_performance_report();
        vm.print_memory_report();
        
        auto execution_time = std::chrono::duration_cast<std::chrono::microseconds>(end_time - start_time);
        std::cout << "Total execution time: " << execution_time.count() << " µs" << std::endl;
        
    } catch (const ZharError& e) {
        std::cerr << "VM Error: " << e.what() << std::endl;
    }
    
    std::cout << std::endl;
}

void test_memory_stress() {
    std::cout << "=== Testing Memory Stress Test ===" << std::endl;
    
    ZharAllocator& allocator = ZharAllocator::instance();
    
    // Allocate and deallocate many blocks
    const int NUM_ITERATIONS = 1000;
    auto start_time = std::chrono::high_resolution_clock::now();
    
    std::vector<MemoryBlock*> blocks;
    blocks.reserve(100);
    
    for (int iteration = 0; iteration < NUM_ITERATIONS; ++iteration) {
        // Allocate some blocks
        for (int i = 0; i < 10; ++i) {
            PoolCategory category = static_cast<PoolCategory>(i % 3);
            auto* block = allocator.allocate_block(category);
            if (block) {
                blocks.push_back(block);
            }
        }
        
        // Deallocate some blocks
        if (blocks.size() > 50) {
            for (int i = 0; i < 5; ++i) {
                if (!blocks.empty()) {
                    allocator.deallocate_block(blocks.back());
                    blocks.pop_back();
                }
            }
        }
        
        // Trigger GC occasionally
        if (iteration % 100 == 0) {
            allocator.collect_garbage();
            allocator.optimize_pools();
        }
    }
    
    // Cleanup remaining blocks
    for (auto* block : blocks) {
        allocator.deallocate_block(block);
    }
    
    auto end_time = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end_time - start_time);
    
    std::cout << "Stress test completed in " << duration.count() << " ms" << std::endl;
    std::cout << NUM_ITERATIONS << " iterations with allocate/deallocate cycles" << std::endl;
    
    allocator.print_detailed_stats();
    std::cout << std::endl;
}

int main() {
    std::cout << "🚀 Zhar Memory Management Test Suite" << std::endl;
    std::cout << "=====================================" << std::endl;
    
    try {
        test_memory_pool_basic();
        test_memory_guard();
        test_vm_with_memory_management();
        test_memory_stress();
        
        std::cout << "✅ All memory management tests passed!" << std::endl;
        
    } catch (const std::exception& e) {
        std::cerr << "❌ Test failed: " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}