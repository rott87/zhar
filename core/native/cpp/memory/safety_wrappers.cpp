/**
 * ЖАР C++ Core - Safety Wrappers Implementation
 */

#include "safety_wrappers.h"
#include <iostream>
#include <vector>
#include <algorithm>
#include <mutex>

#if ZHAR_DEBUG_MEMORY

namespace zhar {
namespace memory {

void DebugMemoryTracker::track_allocation(void* ptr, size_t size, const char* file, int line) {
    std::lock_guard<std::mutex> lock(mutex_);
    allocations_.push_back({ptr, size, file, line});
}

void DebugMemoryTracker::track_deallocation(void* ptr, const char* file, int line) {
    std::lock_guard<std::mutex> lock(mutex_);
    auto it = std::find_if(allocations_.begin(), allocations_.end(),
        [ptr](const AllocationInfo& info) { return info.ptr == ptr; });
    
    if (it != allocations_.end()) {
        allocations_.erase(it);
    } else {
        std::cerr << "Warning: Double free or invalid pointer deallocation at "
                  << file << ":" << line << std::endl;
    }
}

void DebugMemoryTracker::check_leaks() {
    std::lock_guard<std::mutex> lock(mutex_);
    if (!allocations_.empty()) {
        std::cerr << "Memory leaks detected (" << allocations_.size() << "):" << std::endl;
        for (const auto& info : allocations_) {
            std::cerr << "  Leaked " << info.size << " bytes at "
                      << info.file << ":" << info.line << std::endl;
        }
    }
}

void DebugMemoryTracker::print_stats() const {
    std::lock_guard<std::mutex> lock(mutex_);
    size_t total_size = 0;
    for (const auto& info : allocations_) {
        total_size += info.size;
    }
    std::cout << "Debug Memory Tracker:" << std::endl;
    std::cout << "  Active allocations: " << allocations_.size() << std::endl;
    std::cout << "  Total allocated: " << total_size << " bytes" << std::endl;
}

DebugMemoryTracker::~DebugMemoryTracker() {
    check_leaks();
}

} // namespace memory
} // namespace zhar

#endif // ZHAR_DEBUG_MEMORY

