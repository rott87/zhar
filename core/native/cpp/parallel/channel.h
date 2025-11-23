/**
 * ЖАР C++ Core - Channel
 * 
 * Thread-safe channel за комуникация между задачи
 * Подобен на Go channels
 */

#ifndef ZHAR_CHANNEL_H
#define ZHAR_CHANNEL_H

#include <queue>
#include <mutex>
#include <condition_variable>
#include <optional>
#include <memory>

namespace zhar {
namespace parallel {

/**
 * Thread-safe channel for inter-task communication
 * 
 * Подобен на Go channels - блокиращ send/receive
 */
template<typename T>
class Channel {
public:
    // Create channel with optional buffer size (0 = unbuffered)
    explicit Channel(size_t buffer_size = 0) 
        : buffer_size_(buffer_size), closed_(false) {}
    
    // Non-copyable
    Channel(const Channel&) = delete;
    Channel& operator=(const Channel&) = delete;
    
    // Moveable
    Channel(Channel&&) = default;
    Channel& operator=(Channel&&) = default;
    
    // Send value (blocks if buffer is full)
    bool send(const T& value) {
        std::unique_lock<std::mutex> lock(mutex_);
        
        if (closed_) {
            return false; // Channel is closed
        }
        
        // Wait if buffer is full
        send_cv_.wait(lock, [this] {
            return buffer_.size() < buffer_size_ || closed_;
        });
        
        if (closed_) {
            return false;
        }
        
        buffer_.push(value);
        receive_cv_.notify_one();
        return true;
    }
    
    // Send value (move semantics)
    bool send(T&& value) {
        std::unique_lock<std::mutex> lock(mutex_);
        
        if (closed_) {
            return false;
        }
        
        send_cv_.wait(lock, [this] {
            return buffer_.size() < buffer_size_ || closed_;
        });
        
        if (closed_) {
            return false;
        }
        
        buffer_.push(std::move(value));
        receive_cv_.notify_one();
        return true;
    }
    
    // Receive value (blocks until value is available)
    std::optional<T> receive() {
        std::unique_lock<std::mutex> lock(mutex_);
        
        // Wait for value or channel closure
        receive_cv_.wait(lock, [this] {
            return !buffer_.empty() || closed_;
        });
        
        if (buffer_.empty() && closed_) {
            return std::nullopt; // Channel closed and empty
        }
        
        T value = std::move(buffer_.front());
        buffer_.pop();
        send_cv_.notify_one();
        return value;
    }
    
    // Try receive (non-blocking)
    std::optional<T> try_receive() {
        std::lock_guard<std::mutex> lock(mutex_);
        
        if (buffer_.empty()) {
            return std::nullopt;
        }
        
        T value = std::move(buffer_.front());
        buffer_.pop();
        send_cv_.notify_one();
        return value;
    }
    
    // Close channel
    void close() {
        std::lock_guard<std::mutex> lock(mutex_);
        closed_ = true;
        receive_cv_.notify_all();
        send_cv_.notify_all();
    }
    
    // Check if channel is closed
    bool is_closed() const {
        std::lock_guard<std::mutex> lock(mutex_);
        return closed_;
    }
    
    // Get current buffer size
    size_t size() const {
        std::lock_guard<std::mutex> lock(mutex_);
        return buffer_.size();
    }
    
private:
    size_t buffer_size_;
    std::queue<T> buffer_;
    mutable std::mutex mutex_;
    std::condition_variable send_cv_;
    std::condition_variable receive_cv_;
    bool closed_;
};

} // namespace parallel
} // namespace zhar

#endif // ZHAR_CHANNEL_H







