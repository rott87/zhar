/**
 * ЖАР C++ Core - Safety Wrappers
 * 
 * RAII wrappers и safety checks за memory safety
 */

#ifndef ZHAR_SAFETY_WRAPPERS_H
#define ZHAR_SAFETY_WRAPPERS_H

#include <cstdint>
#include <cstddef>
#include <stdexcept>
#include <type_traits>
#include <vector>
#include <mutex>
#include <algorithm>

namespace zhar {
namespace memory {

#ifdef DEBUG
    #define ZHAR_DEBUG_MEMORY 1
#else
    #define ZHAR_DEBUG_MEMORY 0
#endif

/**
 * Non-null pointer wrapper
 * 
 * Гарантира, че указателят никога не е null
 */
template<typename T>
class NonNull {
public:
    NonNull() = delete; // Cannot create null NonNull
    
    explicit NonNull(T* ptr) : ptr_(ptr) {
        if (!ptr_) {
            throw std::invalid_argument("NonNull cannot be initialized with nullptr");
        }
    }
    
    // Non-copyable (raw pointer semantics)
    NonNull(const NonNull&) = default;
    NonNull& operator=(const NonNull&) = default;
    
    // Pointer operations
    T* get() const { return ptr_; }
    T* operator->() const { return ptr_; }
    T& operator*() const { return *ptr_; }
    
    // Implicit conversion to raw pointer (dangerous, but sometimes necessary)
    operator T*() const { return ptr_; }
    
private:
    T* ptr_;
};

/**
 * Bounds-checked span for arrays
 * 
 * Гарантира безопасен достъп до array elements
 */
template<typename T>
class Span {
public:
    Span() : data_(nullptr), size_(0) {}
    
    Span(T* data, size_t size) : data_(data), size_(size) {
        if (data_ && size_ == 0) {
            throw std::invalid_argument("Span with data must have size > 0");
        }
    }
    
    template<size_t N>
    Span(T(&array)[N]) : data_(array), size_(N) {}
    
    template<typename Container>
    Span(Container& container) 
        : data_(container.data()), size_(container.size()) {}
    
    // Accessors
    T* data() const { return data_; }
    size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    
    // Element access with bounds checking
    T& operator[](size_t index) {
        check_bounds(index);
        return data_[index];
    }
    
    const T& operator[](size_t index) const {
        check_bounds(index);
        return data_[index];
    }
    
    T& at(size_t index) {
        check_bounds(index);
        return data_[index];
    }
    
    const T& at(size_t index) const {
        check_bounds(index);
        return data_[index];
    }
    
    // Iterator support
    T* begin() const { return data_; }
    T* end() const { return data_ + size_; }
    
    // Subspan
    Span<T> subspan(size_t offset, size_t count) const {
        if (offset > size_) {
            throw std::out_of_range("Span::subspan: offset out of range");
        }
        if (offset + count > size_) {
            throw std::out_of_range("Span::subspan: count out of range");
        }
        return Span<T>(data_ + offset, count);
    }
    
private:
    void check_bounds(size_t index) const {
        if (index >= size_) {
            throw std::out_of_range("Span::operator[]: index out of range");
        }
    }
    
    T* data_;
    size_t size_;
};

/**
 * Handle wrapper for opaque handles
 * 
 * Тип-безопасна обвивка за C-style handles
 */
template<typename HandleType>
class Handle {
public:
    Handle() : handle_(invalid_handle()) {}
    
    explicit Handle(HandleType handle) : handle_(handle) {}
    
    // Check if handle is valid
    bool is_valid() const {
        return handle_ != invalid_handle();
    }
    
    explicit operator bool() const {
        return is_valid();
    }
    
    // Get raw handle
    HandleType get() const { return handle_; }
    
    // Comparison
    bool operator==(const Handle& other) const {
        return handle_ == other.handle_;
    }
    
    bool operator!=(const Handle& other) const {
        return handle_ != other.handle_;
    }
    
    // Reset to invalid
    void reset() {
        handle_ = invalid_handle();
    }
    
private:
    static HandleType invalid_handle() {
        if constexpr (std::is_pointer_v<HandleType>) {
            return nullptr;
        } else if constexpr (std::is_integral_v<HandleType>) {
            return HandleType(0);
        } else {
            return HandleType{};
        }
    }
    
    HandleType handle_;
};

#if ZHAR_DEBUG_MEMORY

/**
 * Debug memory tracker
 * 
 * Track allocations and deallocations in debug mode
 */
class DebugMemoryTracker {
public:
    static DebugMemoryTracker& instance() {
        static DebugMemoryTracker tracker;
        return tracker;
    }
    
    void track_allocation(void* ptr, size_t size, const char* file, int line);
    void track_deallocation(void* ptr, const char* file, int line);
    
    void check_leaks();
    void print_stats() const;
    
private:
    DebugMemoryTracker() = default;
    ~DebugMemoryTracker();
    
    struct AllocationInfo {
        void* ptr;
        size_t size;
        const char* file;
        int line;
    };
    
    std::vector<AllocationInfo> allocations_;
    mutable std::mutex mutex_;
};

#define ZHAR_TRACK_ALLOC(ptr, size) \
    DebugMemoryTracker::instance().track_allocation(ptr, size, __FILE__, __LINE__)

#define ZHAR_TRACK_DEALLOC(ptr) \
    DebugMemoryTracker::instance().track_deallocation(ptr, __FILE__, __LINE__)

#else

#define ZHAR_TRACK_ALLOC(ptr, size) ((void)0)
#define ZHAR_TRACK_DEALLOC(ptr) ((void)0)

#endif // ZHAR_DEBUG_MEMORY

} // namespace memory
} // namespace zhar

#endif // ZHAR_SAFETY_WRAPPERS_H

