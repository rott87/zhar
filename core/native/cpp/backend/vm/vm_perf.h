/**
 * ЖАР C++ Core v2 - VM Performance Optimizations
 * 
 * Performance helper функции и оптимизации за VM
 */

#ifndef ZHAR_VM_PERF_H
#define ZHAR_VM_PERF_H

#include "vm.h"
#include <chrono>
#include <string>
#include <unordered_map>
#include <vector>

namespace zhar {
namespace backend {

/**
 * Performance statistics за VM
 */
struct VMPerformanceStats {
    size_t instructions_executed;
    size_t function_calls;
    size_t stack_operations;
    size_t variable_accesses;
    std::chrono::milliseconds execution_time;
    
    VMPerformanceStats()
        : instructions_executed(0)
        , function_calls(0)
        , stack_operations(0)
        , variable_accesses(0)
        , execution_time(0)
    {}
};

/**
 * Performance profiler за VM
 */
class VMPerformanceProfiler {
public:
    VMPerformanceProfiler() = default;
    
    // Start profiling
    void start();
    
    // Stop profiling
    void stop();
    
    // Get statistics
    VMPerformanceStats get_stats() const { return stats_; }
    
    // Reset statistics
    void reset();
    
    // Increment counters
    void increment_instructions() { stats_.instructions_executed++; }
    void increment_function_calls() { stats_.function_calls++; }
    void increment_stack_ops() { stats_.stack_operations++; }
    void increment_variable_accesses() { stats_.variable_accesses++; }
    
    // Format statistics as string
    std::string format_stats() const;
    
private:
    VMPerformanceStats stats_;
    std::chrono::steady_clock::time_point start_time_;
    bool profiling_ = false;
};

/**
 * Stack pre-allocation helper
 * 
 * Предварително заделяне на памет за стека за по-добра производителност
 */
class StackPreallocator {
public:
    static constexpr size_t DEFAULT_STACK_SIZE = 1024;
    
    explicit StackPreallocator(size_t initial_size = DEFAULT_STACK_SIZE)
        : initial_size_(initial_size)
    {}
    
    // Pre-allocate stack
    template<typename T>
    void preallocate(std::vector<T>& stack) const {
        stack.reserve(initial_size_);
    }
    
private:
    size_t initial_size_;
};

/**
 * Value pool за memory optimization
 * 
 * Object pooling за Value обекти за намаляване на allocations
 */
class ValuePool {
public:
    ValuePool() = default;
    
    // Get value from pool (or create new)
    Value acquire();
    
    // Return value to pool
    void release(const Value& value);
    
    // Clear pool
    void clear();
    
    // Get pool statistics
    size_t pool_size() const { return pool_.size(); }
    size_t total_acquired() const { return total_acquired_; }
    size_t total_released() const { return total_released_; }
    
private:
    std::vector<Value> pool_;
    size_t total_acquired_ = 0;
    size_t total_released_ = 0;
};

/**
 * Variable cache за по-бърз достъп
 * 
 * Кеширане на често използвани променливи
 */
class VariableCache {
public:
    static constexpr size_t DEFAULT_CACHE_SIZE = 64;
    
    explicit VariableCache(size_t cache_size = DEFAULT_CACHE_SIZE)
        : cache_size_(cache_size)
    {}
    
    // Get variable from cache
    bool get(const std::string& name, Value& value) const;
    
    // Put variable in cache
    void put(const std::string& name, const Value& value);
    
    // Clear cache
    void clear();
    
    // Get cache statistics
    size_t hits() const { return hits_; }
    size_t misses() const { return misses_; }
    double hit_rate() const {
        size_t total = hits_ + misses_;
        return total > 0 ? static_cast<double>(hits_) / total : 0.0;
    }
    
private:
    std::unordered_map<std::string, Value> cache_;
    size_t cache_size_;
    mutable size_t hits_ = 0;
    mutable size_t misses_ = 0;
};

} // namespace backend
} // namespace zhar

#endif // ZHAR_VM_PERF_H

