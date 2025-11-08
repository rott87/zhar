#pragma once

#include <memory>
#include <vector>
#include <queue>
#include <mutex>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstring>
#include <cstdlib>

namespace zhar {

// Memory pool размери за различни обекти
constexpr size_t SMALL_OBJECT_SIZE = 64;    // За ZharInt, ZharFloat, ZharBool
constexpr size_t MEDIUM_OBJECT_SIZE = 256;  // За ZharString, малки списъци
constexpr size_t LARGE_OBJECT_SIZE = 1024;  // За ZharList, ZharDict

// Pool allocation categories
enum class PoolCategory {
    SMALL = 0,   // 64 bytes
    MEDIUM = 1,  // 256 bytes  
    LARGE = 2,   // 1024 bytes
    CUSTOM = 3   // fallback към standard allocator
};

// Forward declarations
class MemoryPool;
class ZharAllocator;

/**
 * Memory Block за pool allocation
 */
struct MemoryBlock {
    void* data;
    size_t size;
    PoolCategory category;
    bool in_use;
    std::atomic<uint32_t> ref_count{1};
    
    MemoryBlock(size_t block_size, PoolCategory cat) 
        : size(block_size), category(cat), in_use(false) {
        data = std::aligned_alloc(32, block_size); // 32-byte alignment за SIMD
    }
    
    ~MemoryBlock() {
        if (data) {
            std::free(data);
        }
    }
    
    void reset() {
        in_use = false;
        ref_count = 1;
        // Zero out data за security
        std::memset(data, 0, size);
    }
};

/**
 * Thread-safe Memory Pool за конкретен размер
 */
class MemoryPool {
private:
    std::vector<std::unique_ptr<MemoryBlock>> blocks_;
    std::queue<MemoryBlock*> free_blocks_;
    std::mutex mutex_;
    size_t block_size_;
    size_t pool_size_;
    PoolCategory category_;
    std::atomic<size_t> allocated_count_{0};
    std::atomic<size_t> total_allocations_{0};
    
public:
    explicit MemoryPool(size_t block_size, PoolCategory category, size_t initial_size = 100);
    ~MemoryPool();
    
    // Основни операции
    MemoryBlock* allocate();
    void deallocate(MemoryBlock* block);
    
    // Pool management
    void expand(size_t additional_blocks = 50);
    void shrink();
    
    // Statistics
    size_t allocated_count() const { return allocated_count_.load(); }
    size_t total_allocations() const { return total_allocations_.load(); }
    size_t available_blocks() const;
    double utilization() const;
    
    // Debug info
    void print_stats() const;
};

/**
 * Multi-pool Memory Allocator за всички Zhar обекти
 */
class ZharAllocator {
private:
    std::array<std::unique_ptr<MemoryPool>, 3> pools_;
    std::mutex allocation_mutex_;
    
    // Statistics
    std::atomic<size_t> total_allocated_{0};
    std::atomic<size_t> total_deallocated_{0};
    std::atomic<size_t> fallback_allocations_{0};
    
public:
    ZharAllocator();
    ~ZharAllocator();
    
    // Main allocation interface
    void* allocate(size_t size);
    void deallocate(void* ptr, size_t size);
    
    // Memory block interface
    MemoryBlock* allocate_block(PoolCategory category);
    void deallocate_block(MemoryBlock* block);
    
    // Pool management
    void collect_garbage();
    void optimize_pools();
    
    // Statistics
    struct AllocatorStats {
        size_t total_allocated;
        size_t total_deallocated;
        size_t currently_allocated;
        size_t fallback_allocations;
        double small_pool_utilization;
        double medium_pool_utilization;
        double large_pool_utilization;
    };
    
    AllocatorStats get_stats() const;
    void print_detailed_stats() const;
    
    // Singleton access
    static ZharAllocator& instance();
};

/**
 * RAII Memory Guard за automatic cleanup
 */
class MemoryGuard {
private:
    MemoryBlock* block_;
    ZharAllocator* allocator_;
    
public:
    explicit MemoryGuard(MemoryBlock* block, ZharAllocator* alloc = nullptr) 
        : block_(block), allocator_(alloc ? alloc : &ZharAllocator::instance()) {}
    
    ~MemoryGuard() {
        if (block_) {
            allocator_->deallocate_block(block_);
        }
    }
    
    // Move semantics
    MemoryGuard(MemoryGuard&& other) noexcept 
        : block_(other.block_), allocator_(other.allocator_) {
        other.block_ = nullptr;
    }
    
    MemoryGuard& operator=(MemoryGuard&& other) noexcept {
        if (this != &other) {
            if (block_) {
                allocator_->deallocate_block(block_);
            }
            block_ = other.block_;
            allocator_ = other.allocator_;
            other.block_ = nullptr;
        }
        return *this;
    }
    
    // No copy
    MemoryGuard(const MemoryGuard&) = delete;
    MemoryGuard& operator=(const MemoryGuard&) = delete;
    
    // Access
    MemoryBlock* get() const { return block_; }
    void* data() const { return block_ ? block_->data : nullptr; }
    size_t size() const { return block_ ? block_->size : 0; }
    
    // Release ownership
    MemoryBlock* release() {
        MemoryBlock* tmp = block_;
        block_ = nullptr;
        return tmp;
    }
};

/**
 * Fast allocator за временни обекти
 */
template<typename T>
class ZharObjectAllocator {
private:
    static PoolCategory determine_category() {
        if constexpr (sizeof(T) <= SMALL_OBJECT_SIZE) {
            return PoolCategory::SMALL;
        } else if constexpr (sizeof(T) <= MEDIUM_OBJECT_SIZE) {
            return PoolCategory::MEDIUM;  
        } else if constexpr (sizeof(T) <= LARGE_OBJECT_SIZE) {
            return PoolCategory::LARGE;
        } else {
            return PoolCategory::CUSTOM;
        }
    }
    
public:
    using value_type = T;
    
    template<typename U>
    struct rebind {
        using other = ZharObjectAllocator<U>;
    };
    
    T* allocate(size_t n) {
        if (n == 1) {
            auto category = determine_category();
            if (category != PoolCategory::CUSTOM) {
                auto* block = ZharAllocator::instance().allocate_block(category);
                return static_cast<T*>(block->data);
            }
        }
        // Fallback за големи/множествени allocation
        return static_cast<T*>(std::malloc(n * sizeof(T)));
    }
    
    void deallocate(T* ptr, size_t n) {
        if (n == 1) {
            // Опит за pool deallocation
            // Note: в реални implementации тук трябва lookup на block по адреса
            // За простота използваме стандартния free
        }
        std::free(ptr);
    }
};

// Helper macros за лесна употреба
#define ZHAR_ALLOCATE(size) ZharAllocator::instance().allocate(size)
#define ZHAR_DEALLOCATE(ptr, size) ZharAllocator::instance().deallocate(ptr, size)
#define ZHAR_MEMORY_GUARD(size) MemoryGuard(ZharAllocator::instance().allocate_block(\
    size <= SMALL_OBJECT_SIZE ? PoolCategory::SMALL : \
    size <= MEDIUM_OBJECT_SIZE ? PoolCategory::MEDIUM : \
    size <= LARGE_OBJECT_SIZE ? PoolCategory::LARGE : PoolCategory::CUSTOM))

} // namespace zhar