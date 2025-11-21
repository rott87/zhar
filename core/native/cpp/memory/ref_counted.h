/**
 * ЖАР C++ Core - Reference Counting
 * 
 * Thread-safe reference counting за runtime обекти
 */

#ifndef ZHAR_REF_COUNTED_H
#define ZHAR_REF_COUNTED_H

#include <atomic>
#include <cstdint>

namespace zhar {
namespace memory {

/**
 * Base class for reference-counted objects
 * 
 * Thread-safe reference counting с atomic operations
 */
class RefCounted {
public:
    RefCounted() : ref_count_(1) {}
    virtual ~RefCounted() = default;
    
    // Non-copyable
    RefCounted(const RefCounted&) = delete;
    RefCounted& operator=(const RefCounted&) = delete;
    
    // Increment reference count
    void add_ref() const {
        ref_count_.fetch_add(1, std::memory_order_relaxed);
    }
    
    // Decrement reference count, return true if should be deleted
    bool release_ref() const {
        uint32_t old_count = ref_count_.fetch_sub(1, std::memory_order_acq_rel);
        if (old_count == 1) {
            // Last reference - memory fence ensures all operations complete
            std::atomic_thread_fence(std::memory_order_acquire);
            return true;
        }
        return false;
    }
    
    // Get current reference count
    uint32_t ref_count() const {
        return ref_count_.load(std::memory_order_relaxed);
    }
    
protected:
    mutable std::atomic<uint32_t> ref_count_;
};

/**
 * RAII wrapper for reference-counted objects
 * 
 * Автоматично управление на reference count
 */
template<typename T>
class Ref {
public:
    Ref() : ptr_(nullptr) {}
    
    explicit Ref(T* ptr) : ptr_(ptr) {
        if (ptr_) {
            ptr_->add_ref();
        }
    }
    
    // Copy constructor
    Ref(const Ref& other) : ptr_(other.ptr_) {
        if (ptr_) {
            ptr_->add_ref();
        }
    }
    
    // Move constructor
    Ref(Ref&& other) noexcept : ptr_(other.ptr_) {
        other.ptr_ = nullptr;
    }
    
    // Destructor
    ~Ref() {
        release_internal();
    }
    
    // Copy assignment
    Ref& operator=(const Ref& other) {
        if (this != &other) {
            release_internal();
            ptr_ = other.ptr_;
            if (ptr_) {
                ptr_->add_ref();
            }
        }
        return *this;
    }
    
    // Move assignment
    Ref& operator=(Ref&& other) noexcept {
        if (this != &other) {
            release_internal();
            ptr_ = other.ptr_;
            other.ptr_ = nullptr;
        }
        return *this;
    }
    
    // Pointer operations
    T* get() const { return ptr_; }
    T* operator->() const { return ptr_; }
    T& operator*() const { return *ptr_; }
    explicit operator bool() const { return ptr_ != nullptr; }
    
    // Comparison
    bool operator==(const Ref& other) const {
        return ptr_ == other.ptr_;
    }
    
    bool operator!=(const Ref& other) const {
        return ptr_ != other.ptr_;
    }
    
    // Reset
    void reset(T* ptr = nullptr) {
        release_internal();
        ptr_ = ptr;
        if (ptr_) {
            ptr_->add_ref();
        }
    }
    
    // Release ownership without decrementing ref count
    T* release() {
        T* result = ptr_;
        ptr_ = nullptr;
        return result;
    }
    
private:
    void release_internal() {
        if (ptr_) {
            if (ptr_->release_ref()) {
                delete ptr_;
            }
            ptr_ = nullptr;
        }
    }
    
    T* ptr_;
};

// Helper function to create Ref from pointer
template<typename T>
Ref<T> make_ref(T* ptr) {
    return Ref<T>(ptr);
}

} // namespace memory
} // namespace zhar

#endif // ZHAR_REF_COUNTED_H

