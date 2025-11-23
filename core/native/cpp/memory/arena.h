/**
 * ЖАР C++ Core - Arena Allocator
 * 
 * Високопроизводителен arena allocator за IR/AST обекти
 * Всички обекти се освобождават наведнъж при унищожаване на arena
 */

#ifndef ZHAR_ARENA_H
#define ZHAR_ARENA_H

#include <cstdint>
#include <cstddef>
#include <vector>
#include <memory>
#include <cstring>

namespace zhar {
namespace memory {

// Default block size: 64 KB
constexpr size_t DEFAULT_ARENA_BLOCK_SIZE = 64 * 1024;

/**
 * Arena Allocator - бърза алокация за краткотрайни обекти
 * 
 * Всички обекти в arena се освобождават наведнъж при унищожаване
 * Идеален за AST/IR обекти с еднаква продължителност на живота
 */
class Arena {
public:
    explicit Arena(size_t block_size = DEFAULT_ARENA_BLOCK_SIZE);
    ~Arena();
    
    // Non-copyable
    Arena(const Arena&) = delete;
    Arena& operator=(const Arena&) = delete;
    
    // Moveable
    Arena(Arena&& other) noexcept;
    Arena& operator=(Arena&& other) noexcept;
    
    // Allocate memory (aligned)
    void* allocate(size_t size, size_t alignment = alignof(std::max_align_t));
    
    // Template helper for allocating objects
    template<typename T, typename... Args>
    T* allocate(Args&&... args) {
        void* mem = allocate(sizeof(T), alignof(T));
        return new(mem) T(std::forward<Args>(args)...);
    }
    
    // Reset arena (deallocate all blocks)
    void reset();
    
    // Statistics
    size_t bytes_allocated() const { return bytes_allocated_; }
    size_t blocks_count() const { return blocks_.size(); }
    size_t block_size() const { return block_size_; }
    
private:
    struct Block {
        void* data;
        size_t size;
        size_t used;
        
        Block(size_t block_size) 
            : size(block_size), used(0) {
            data = std::aligned_alloc(alignof(std::max_align_t), block_size);
            if (!data) {
                throw std::bad_alloc();
            }
        }
        
        ~Block() {
            if (data) {
                std::free(data);
            }
        }
        
        // Non-copyable
        Block(const Block&) = delete;
        Block& operator=(const Block&) = delete;
        
        // Moveable
        Block(Block&& other) noexcept 
            : data(other.data), size(other.size), used(other.used) {
            other.data = nullptr;
            other.size = 0;
            other.used = 0;
        }
        
        Block& operator=(Block&& other) noexcept {
            if (this != &other) {
                if (data) {
                    std::free(data);
                }
                data = other.data;
                size = other.size;
                used = other.used;
                other.data = nullptr;
                other.size = 0;
                other.used = 0;
            }
            return *this;
        }
    };
    
    std::vector<std::unique_ptr<Block>> blocks_;
    size_t block_size_;
    size_t bytes_allocated_;
    
    Block* current_block();
    Block* allocate_new_block();
};

/**
 * RAII wrapper for Arena-allocated objects
 * 
 * Автоматично унищожава обекта при излизане от scope
 */
template<typename T>
class ArenaPtr {
public:
    ArenaPtr() : ptr_(nullptr), arena_(nullptr) {}
    
    ArenaPtr(T* ptr, Arena* arena) : ptr_(ptr), arena_(arena) {}
    
    ~ArenaPtr() {
        if (ptr_ && arena_) {
            ptr_->~T();
        }
    }
    
    // Non-copyable (arena objects shouldn't be copied)
    ArenaPtr(const ArenaPtr&) = delete;
    ArenaPtr& operator=(const ArenaPtr&) = delete;
    
    // Moveable
    ArenaPtr(ArenaPtr&& other) noexcept 
        : ptr_(other.ptr_), arena_(other.arena_) {
        other.ptr_ = nullptr;
        other.arena_ = nullptr;
    }
    
    ArenaPtr& operator=(ArenaPtr&& other) noexcept {
        if (this != &other) {
            if (ptr_ && arena_) {
                ptr_->~T();
            }
            ptr_ = other.ptr_;
            arena_ = other.arena_;
            other.ptr_ = nullptr;
            other.arena_ = nullptr;
        }
        return *this;
    }
    
    // Pointer operations
    T* get() const { return ptr_; }
    T* operator->() const { return ptr_; }
    T& operator*() const { return *ptr_; }
    explicit operator bool() const { return ptr_ != nullptr; }
    
private:
    T* ptr_;
    Arena* arena_;
};

} // namespace memory
} // namespace zhar

#endif // ZHAR_ARENA_H







