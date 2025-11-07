// -*- coding: utf-8 -*-
// core/native/cpp/zhar_memory.hpp
// ЖАР Memory Management - RAII classes и smart pointer wrappers
#ifndef ZHAR_MEMORY_HPP
#define ZHAR_MEMORY_HPP

#include <memory>
#include <vector>
#include <cstdlib>
#include <cstring>
#include <stdexcept>

namespace zhar {

// ================================
// RAII Memory Manager
// ================================

/**
 * RAII wrapper за автоматично управление на C-style памет
 */
template<typename T>
class AlignedBuffer {
private:
    T* data_;
    size_t size_;
    size_t alignment_;

public:
    explicit AlignedBuffer(size_t size, size_t alignment = 32) 
        : size_(size), alignment_(alignment) {
        // Aligned memory allocation
        if (posix_memalign(reinterpret_cast<void**>(&data_), alignment_, size_ * sizeof(T)) != 0) {
            throw std::bad_alloc();
        }
        // Zero-initialize
        std::memset(data_, 0, size_ * sizeof(T));
    }

    ~AlignedBuffer() {
        if (data_) {
            std::free(data_);
        }
    }

    // Move constructor
    AlignedBuffer(AlignedBuffer&& other) noexcept
        : data_(other.data_), size_(other.size_), alignment_(other.alignment_) {
        other.data_ = nullptr;
        other.size_ = 0;
    }

    // Move assignment
    AlignedBuffer& operator=(AlignedBuffer&& other) noexcept {
        if (this != &other) {
            if (data_) {
                std::free(data_);
            }
            data_ = other.data_;
            size_ = other.size_;
            alignment_ = other.alignment_;
            other.data_ = nullptr;
            other.size_ = 0;
        }
        return *this;
    }

    // Delete copy constructor and assignment
    AlignedBuffer(const AlignedBuffer&) = delete;
    AlignedBuffer& operator=(const AlignedBuffer&) = delete;

    // Access methods
    T* data() { return data_; }
    const T* data() const { return data_; }
    size_t size() const { return size_; }
    size_t alignment() const { return alignment_; }
    
    T& operator[](size_t idx) { return data_[idx]; }
    const T& operator[](size_t idx) const { return data_[idx]; }
    
    T* begin() { return data_; }
    T* end() { return data_ + size_; }
    const T* begin() const { return data_; }
    const T* end() const { return data_ + size_; }
};

// ================================
// Smart Matrix Class
// ================================

/**
 * RAII Matrix class с автоматично memory management
 */
template<typename T>
class Matrix {
private:
    AlignedBuffer<T> buffer_;
    size_t rows_;
    size_t cols_;

public:
    Matrix(size_t rows, size_t cols) 
        : buffer_(rows * cols), rows_(rows), cols_(cols) {}

    // Access methods
    T* data() { return buffer_.data(); }
    const T* data() const { return buffer_.data(); }
    
    size_t rows() const { return rows_; }
    size_t cols() const { return cols_; }
    size_t size() const { return rows_ * cols_; }
    
    // 2D indexing
    T& operator()(size_t row, size_t col) {
        return buffer_[row * cols_ + col];
    }
    const T& operator()(size_t row, size_t col) const {
        return buffer_[row * cols_ + col];
    }
    
    // Row access
    T* row(size_t r) { return buffer_.data() + r * cols_; }
    const T* row(size_t r) const { return buffer_.data() + r * cols_; }
    
    // Fill methods
    void fill(T value) {
        std::fill(buffer_.begin(), buffer_.end(), value);
    }
    
    void zero() { fill(T(0)); }
    
    // Move semantics
    Matrix(Matrix&&) = default;
    Matrix& operator=(Matrix&&) = default;
    
    // Delete copy semantics for safety
    Matrix(const Matrix&) = delete;
    Matrix& operator=(const Matrix&) = delete;
};

// ================================
// Memory Pool для frequent allocations
// ================================

/**
 * Simple memory pool за често използвани размери
 */
template<typename T>
class MemoryPool {
private:
    std::vector<std::unique_ptr<AlignedBuffer<T>>> available_;
    size_t buffer_size_;
    
public:
    explicit MemoryPool(size_t buffer_size) : buffer_size_(buffer_size) {}
    
    std::unique_ptr<AlignedBuffer<T>> acquire() {
        if (!available_.empty()) {
            auto buffer = std::move(available_.back());
            available_.pop_back();
            return buffer;
        }
        return std::make_unique<AlignedBuffer<T>>(buffer_size_);
    }
    
    void release(std::unique_ptr<AlignedBuffer<T>> buffer) {
        if (buffer && buffer->size() == buffer_size_) {
            // Zero the buffer за security
            std::memset(buffer->data(), 0, buffer_size_ * sizeof(T));
            available_.push_back(std::move(buffer));
        }
    }
    
    size_t available_count() const { return available_.size(); }
};

// ================================
// Thread-local pools
// ================================

/**
 * Thread-local memory pools за различни размери
 */
class ThreadLocalPools {
private:
    static thread_local MemoryPool<float> small_pool_;   // 1KB buffers
    static thread_local MemoryPool<float> medium_pool_;  // 64KB buffers  
    static thread_local MemoryPool<float> large_pool_;   // 1MB buffers
    
public:
    static MemoryPool<float>& small() { return small_pool_; }
    static MemoryPool<float>& medium() { return medium_pool_; }
    static MemoryPool<float>& large() { return large_pool_; }
    
    static std::unique_ptr<AlignedBuffer<float>> get_buffer(size_t size) {
        if (size <= 256) {          // <= 1KB
            return small().acquire();
        } else if (size <= 16384) { // <= 64KB
            return medium().acquire();
        } else if (size <= 262144) { // <= 1MB
            return large().acquire();
        } else {
            // Direct allocation за големи размери
            return std::make_unique<AlignedBuffer<float>>(size);
        }
    }
    
    static void return_buffer(std::unique_ptr<AlignedBuffer<float>> buffer) {
        if (!buffer) return;
        
        size_t size = buffer->size();
        if (size <= 256) {
            small().release(std::move(buffer));
        } else if (size <= 16384) {
            medium().release(std::move(buffer));
        } else if (size <= 262144) {
            large().release(std::move(buffer));
        }
        // Large buffers се deallocate автоматично
    }
};

// Thread-local pool instances
thread_local MemoryPool<float> ThreadLocalPools::small_pool_(256);      // 1KB
thread_local MemoryPool<float> ThreadLocalPools::medium_pool_(16384);   // 64KB  
thread_local MemoryPool<float> ThreadLocalPools::large_pool_(262144);   // 1MB

} // namespace zhar

#endif // ZHAR_MEMORY_HPP