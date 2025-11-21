/**
 * ЖАР C++ Core - Arena Allocator Implementation
 */

#include "arena.h"
#include <stdexcept>
#ifdef _WIN32
#include <malloc.h>
#endif

namespace zhar {
namespace memory {

Arena::Arena(size_t block_size) 
    : block_size_(block_size), bytes_allocated_(0) {
    if (block_size_ == 0) {
        block_size_ = DEFAULT_ARENA_BLOCK_SIZE;
    }
}

Arena::~Arena() {
    reset();
}

Arena::Arena(Arena&& other) noexcept
    : blocks_(std::move(other.blocks_)),
      block_size_(other.block_size_),
      bytes_allocated_(other.bytes_allocated_) {
    other.block_size_ = 0;
    other.bytes_allocated_ = 0;
}

Arena& Arena::operator=(Arena&& other) noexcept {
    if (this != &other) {
        reset();
        blocks_ = std::move(other.blocks_);
        block_size_ = other.block_size_;
        bytes_allocated_ = other.bytes_allocated_;
        other.block_size_ = 0;
        other.bytes_allocated_ = 0;
    }
    return *this;
}

void* Arena::allocate(size_t size, size_t alignment) {
    if (size == 0) {
        return nullptr;
    }
    
    // Align size to alignment boundary
    size = (size + alignment - 1) & ~(alignment - 1);
    
    Block* block = current_block();
    
    // Check if current block has enough space
    if (block) {
        size_t aligned_pos = (block->used + alignment - 1) & ~(alignment - 1);
        if (aligned_pos + size <= block->size) {
            void* result = static_cast<char*>(block->data) + aligned_pos;
            block->used = aligned_pos + size;
            bytes_allocated_ += size;
            return result;
        }
    }
    
    // Need new block
    if (size > block_size_) {
        // Allocate oversized block
        block = allocate_new_block();
        block->size = size;
    } else {
        block = allocate_new_block();
    }
    
    size_t aligned_pos = (block->used + alignment - 1) & ~(alignment - 1);
    void* result = static_cast<char*>(block->data) + aligned_pos;
    block->used = aligned_pos + size;
    bytes_allocated_ += size;
    
    return result;
}

void Arena::reset() {
    blocks_.clear();
    bytes_allocated_ = 0;
}

Arena::Block* Arena::current_block() {
    if (blocks_.empty()) {
        return nullptr;
    }
    return blocks_.back().get();
}

Arena::Block* Arena::allocate_new_block() {
    auto block = std::make_unique<Block>(block_size_);
    Block* result = block.get();
    blocks_.push_back(std::move(block));
    return result;
}

} // namespace memory
} // namespace zhar

