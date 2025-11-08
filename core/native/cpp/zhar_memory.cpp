#include "zhar_memory.h"
#include <iostream>
#include <cstring>
#include <iomanip>
#include <algorithm>

namespace zhar {

// ========================================
// MemoryPool Implementation
// ========================================

MemoryPool::MemoryPool(size_t block_size, PoolCategory category, size_t initial_size)
    : block_size_(block_size), pool_size_(initial_size), category_(category) {
    
    // Pre-allocate initial blocks
    blocks_.reserve(initial_size);
    for (size_t i = 0; i < initial_size; ++i) {
        auto block = std::make_unique<MemoryBlock>(block_size_, category_);
        free_blocks_.push(block.get());
        blocks_.push_back(std::move(block));
    }
}

MemoryPool::~MemoryPool() {
    std::lock_guard<std::mutex> lock(mutex_);
    // Cleanup се прави автоматично от unique_ptr destructors
}

MemoryBlock* MemoryPool::allocate() {
    std::lock_guard<std::mutex> lock(mutex_);
    
    if (free_blocks_.empty()) {
        // Expand pool by 25% when empty
        size_t expand_count = std::max(size_t(1), pool_size_ / 4);
        expand(expand_count);
    }
    
    if (!free_blocks_.empty()) {
        MemoryBlock* block = free_blocks_.front();
        free_blocks_.pop();
        
        block->in_use = true;
        allocated_count_.fetch_add(1);
        total_allocations_.fetch_add(1);
        
        return block;
    }
    
    return nullptr; // Should never happen after expand
}

void MemoryPool::deallocate(MemoryBlock* block) {
    if (!block) return;
    
    std::lock_guard<std::mutex> lock(mutex_);
    
    // Reset block state
    block->reset();
    
    // Return to free list
    free_blocks_.push(block);
    allocated_count_.fetch_sub(1);
}

void MemoryPool::expand(size_t additional_blocks) {
    // Note: mutex должен да бъде locked от caller
    
    size_t old_size = blocks_.size();
    blocks_.reserve(old_size + additional_blocks);
    
    for (size_t i = 0; i < additional_blocks; ++i) {
        auto block = std::make_unique<MemoryBlock>(block_size_, category_);
        free_blocks_.push(block.get());
        blocks_.push_back(std::move(block));
    }
    
    pool_size_ = blocks_.size();
}

void MemoryPool::shrink() {
    std::lock_guard<std::mutex> lock(mutex_);
    
    // Remove unused blocks if pool is >50% free
    if (free_blocks_.size() > pool_size_ / 2) {
        size_t to_remove = free_blocks_.size() / 4; // Remove 25% of free blocks
        
        for (size_t i = 0; i < to_remove && !free_blocks_.empty(); ++i) {
            MemoryBlock* block = free_blocks_.front();
            free_blocks_.pop();
            
            // Find and remove from blocks_ vector
            auto it = std::find_if(blocks_.begin(), blocks_.end(),
                [block](const std::unique_ptr<MemoryBlock>& ptr) {
                    return ptr.get() == block;
                });
            
            if (it != blocks_.end()) {
                blocks_.erase(it);
            }
        }
        
        pool_size_ = blocks_.size();
    }
}

size_t MemoryPool::available_blocks() const {
    std::lock_guard<std::mutex> lock(const_cast<std::mutex&>(mutex_));
    return free_blocks_.size();
}

double MemoryPool::utilization() const {
    if (pool_size_ == 0) return 0.0;
    return static_cast<double>(allocated_count_.load()) / pool_size_;
}

void MemoryPool::print_stats() const {
    std::cout << "=== Memory Pool Stats ===" << std::endl;
    std::cout << "Category: " << static_cast<int>(category_) << std::endl;
    std::cout << "Block size: " << block_size_ << " bytes" << std::endl;
    std::cout << "Total blocks: " << pool_size_ << std::endl;
    std::cout << "Allocated blocks: " << allocated_count_.load() << std::endl;
    std::cout << "Available blocks: " << available_blocks() << std::endl;
    std::cout << "Utilization: " << std::fixed << std::setprecision(2) 
              << (utilization() * 100) << "%" << std::endl;
    std::cout << "Total allocations: " << total_allocations_.load() << std::endl;
    std::cout << "=========================" << std::endl;
}

// ========================================
// ZharAllocator Implementation
// ========================================

ZharAllocator::ZharAllocator() {
    // Initialize pools
    pools_[static_cast<size_t>(PoolCategory::SMALL)] = 
        std::make_unique<MemoryPool>(SMALL_OBJECT_SIZE, PoolCategory::SMALL, 200);
    
    pools_[static_cast<size_t>(PoolCategory::MEDIUM)] = 
        std::make_unique<MemoryPool>(MEDIUM_OBJECT_SIZE, PoolCategory::MEDIUM, 100);
    
    pools_[static_cast<size_t>(PoolCategory::LARGE)] = 
        std::make_unique<MemoryPool>(LARGE_OBJECT_SIZE, PoolCategory::LARGE, 50);
}

ZharAllocator::~ZharAllocator() {
    // Cleanup автоматично от unique_ptr destructors
}

void* ZharAllocator::allocate(size_t size) {
    PoolCategory category;
    
    if (size <= SMALL_OBJECT_SIZE) {
        category = PoolCategory::SMALL;
    } else if (size <= MEDIUM_OBJECT_SIZE) {
        category = PoolCategory::MEDIUM;
    } else if (size <= LARGE_OBJECT_SIZE) {
        category = PoolCategory::LARGE;
    } else {
        // Fallback за много големи обекти
        fallback_allocations_.fetch_add(1);
        return std::malloc(size);
    }
    
    MemoryBlock* block = allocate_block(category);
    if (block) {
        total_allocated_.fetch_add(1);
        return block->data;
    }
    
    // Fallback при проблем с pool
    fallback_allocations_.fetch_add(1);
    return std::malloc(size);
}

void ZharAllocator::deallocate(void* ptr, size_t size) {
    if (!ptr) return;
    
    // Determine pool category for proper handling
    if (size <= SMALL_OBJECT_SIZE) {
        // Small allocation
    } else if (size <= MEDIUM_OBJECT_SIZE) {
        // Medium allocation  
    } else if (size <= LARGE_OBJECT_SIZE) {
        // Large allocation
    } else {
        // Fallback деallocation for very large allocations
        std::free(ptr);
        return;
    }
    
    // За простота използваме стандартния free като fallback
    // В реална implementация тук трябва проверка дали ptr е от pool или malloc
    std::free(ptr);
    total_deallocated_.fetch_add(1);
}

MemoryBlock* ZharAllocator::allocate_block(PoolCategory category) {
    if (category == PoolCategory::CUSTOM) {
        fallback_allocations_.fetch_add(1);
        return nullptr; // Caller should handle fallback
    }
    
    size_t pool_index = static_cast<size_t>(category);
    if (pool_index < pools_.size() && pools_[pool_index]) {
        return pools_[pool_index]->allocate();
    }
    
    return nullptr;
}

void ZharAllocator::deallocate_block(MemoryBlock* block) {
    if (!block) return;
    
    size_t pool_index = static_cast<size_t>(block->category);
    if (pool_index < pools_.size() && pools_[pool_index]) {
        pools_[pool_index]->deallocate(block);
        total_deallocated_.fetch_add(1);
    }
}

void ZharAllocator::collect_garbage() {
    std::lock_guard<std::mutex> lock(allocation_mutex_);
    
    // Shrink pools if they're underutilized
    for (auto& pool : pools_) {
        if (pool && pool->utilization() < 0.3) { // Less than 30% utilized
            pool->shrink();
        }
    }
}

void ZharAllocator::optimize_pools() {
    std::lock_guard<std::mutex> lock(allocation_mutex_);
    
    for (auto& pool : pools_) {
        if (pool) {
            // Expand busy pools
            if (pool->utilization() > 0.9 && pool->available_blocks() < 10) {
                // Expand by 20%
                pool->expand(std::max(size_t(10), pool->allocated_count() / 5));
            }
        }
    }
}

ZharAllocator::AllocatorStats ZharAllocator::get_stats() const {
    AllocatorStats stats;
    stats.total_allocated = total_allocated_.load();
    stats.total_deallocated = total_deallocated_.load();
    stats.currently_allocated = stats.total_allocated - stats.total_deallocated;
    stats.fallback_allocations = fallback_allocations_.load();
    
    if (pools_[0]) stats.small_pool_utilization = pools_[0]->utilization();
    if (pools_[1]) stats.medium_pool_utilization = pools_[1]->utilization();
    if (pools_[2]) stats.large_pool_utilization = pools_[2]->utilization();
    
    return stats;
}

void ZharAllocator::print_detailed_stats() const {
    auto stats = get_stats();
    
    std::cout << "========== Zhar Allocator Stats ==========" << std::endl;
    std::cout << "Total allocations: " << stats.total_allocated << std::endl;
    std::cout << "Total deallocations: " << stats.total_deallocated << std::endl;
    std::cout << "Currently allocated: " << stats.currently_allocated << std::endl;
    std::cout << "Fallback allocations: " << stats.fallback_allocations << std::endl;
    std::cout << std::endl;
    
    std::cout << "Pool utilization:" << std::endl;
    std::cout << "  Small pool:  " << std::fixed << std::setprecision(1) 
              << (stats.small_pool_utilization * 100) << "%" << std::endl;
    std::cout << "  Medium pool: " << std::fixed << std::setprecision(1)
              << (stats.medium_pool_utilization * 100) << "%" << std::endl;
    std::cout << "  Large pool:  " << std::fixed << std::setprecision(1)
              << (stats.large_pool_utilization * 100) << "%" << std::endl;
    std::cout << "==========================================" << std::endl;
    
    // Detailed pool stats
    if (pools_[0]) {
        std::cout << "\nSmall Pool Details:" << std::endl;
        pools_[0]->print_stats();
    }
    if (pools_[1]) {
        std::cout << "\nMedium Pool Details:" << std::endl;
        pools_[1]->print_stats();
    }
    if (pools_[2]) {
        std::cout << "\nLarge Pool Details:" << std::endl;
        pools_[2]->print_stats();
    }
}

ZharAllocator& ZharAllocator::instance() {
    static ZharAllocator allocator;
    return allocator;
}

} // namespace zhar