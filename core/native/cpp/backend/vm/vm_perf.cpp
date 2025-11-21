/**
 * ЖАР C++ Core v2 - VM Performance Optimizations Implementation
 */

#include "vm_perf.h"
#include <sstream>
#include <iomanip>

namespace zhar {
namespace backend {

void VMPerformanceProfiler::start() {
    start_time_ = std::chrono::steady_clock::now();
    profiling_ = true;
}

void VMPerformanceProfiler::stop() {
    if (profiling_) {
        auto end_time = std::chrono::steady_clock::now();
        auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(
            end_time - start_time_);
        stats_.execution_time = duration;
        profiling_ = false;
    }
}

void VMPerformanceProfiler::reset() {
    stats_ = VMPerformanceStats();
    profiling_ = false;
}

std::string VMPerformanceProfiler::format_stats() const {
    std::ostringstream oss;
    oss << "VM Performance Statistics:\n";
    oss << "  Instructions executed: " << stats_.instructions_executed << "\n";
    oss << "  Function calls: " << stats_.function_calls << "\n";
    oss << "  Stack operations: " << stats_.stack_operations << "\n";
    oss << "  Variable accesses: " << stats_.variable_accesses << "\n";
    oss << "  Execution time: " << stats_.execution_time.count() << " ms\n";
    
    if (stats_.execution_time.count() > 0) {
        double ips = static_cast<double>(stats_.instructions_executed) / 
                    (stats_.execution_time.count() / 1000.0);
        oss << "  Instructions per second: " << std::fixed << std::setprecision(2) 
            << ips << "\n";
    }
    
    return oss.str();
}

Value ValuePool::acquire() {
    total_acquired_++;
    if (!pool_.empty()) {
        Value value = std::move(pool_.back());
        pool_.pop_back();
        return value;
    }
    return Value();
}

void ValuePool::release(const Value& value) {
    total_released_++;
    if (pool_.size() < 1000) {  // Limit pool size
        pool_.push_back(value);
    }
}

void ValuePool::clear() {
    pool_.clear();
}

bool VariableCache::get(const std::string& name, Value& value) const {
    auto it = cache_.find(name);
    if (it != cache_.end()) {
        value = it->second;
        hits_++;
        return true;
    }
    misses_++;
    return false;
}

void VariableCache::put(const std::string& name, const Value& value) {
    if (cache_.size() >= cache_size_) {
        // Remove oldest entry (simple FIFO)
        cache_.erase(cache_.begin());
    }
    cache_[name] = value;
}

void VariableCache::clear() {
    cache_.clear();
    hits_ = 0;
    misses_ = 0;
}

} // namespace backend
} // namespace zhar

