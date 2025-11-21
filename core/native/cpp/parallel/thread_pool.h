/**
 * ЖАР C++ Core - Thread Pool
 * 
 * Високопроизводителен thread pool за паралелно изпълнение на задачи
 */

#ifndef ZHAR_THREAD_POOL_H
#define ZHAR_THREAD_POOL_H

#include "task.h"
#include <thread>
#include <vector>
#include <queue>
#include <mutex>
#include <condition_variable>
#include <atomic>
#include <future>
#include <memory>
#include <functional>

namespace zhar {
namespace parallel {

/**
 * Thread Pool with priority queue
 * 
 * Управлява pool от worker threads и планира задачи според приоритет
 */
class ThreadPool : public ITaskScheduler {
public:
    // Create thread pool with specified number of workers
    explicit ThreadPool(size_t num_workers = std::thread::hardware_concurrency());
    
    // Destructor - waits for all tasks to complete
    ~ThreadPool();
    
    // Non-copyable
    ThreadPool(const ThreadPool&) = delete;
    ThreadPool& operator=(const ThreadPool&) = delete;
    
    // Moveable
    ThreadPool(ThreadPool&&) = delete;
    ThreadPool& operator=(ThreadPool&&) = delete;
    
    // Schedule task (from ITaskScheduler)
    template<typename ResultType>
    TaskResult<ResultType> schedule(std::function<ResultType()> func, 
                                    TaskPriority priority = TaskPriority::NORMAL) {
        auto promise = std::make_shared<std::promise<ResultType>>();
        auto future = promise->get_future();
        
        {
            std::lock_guard<std::mutex> lock(queue_mutex_);
            if (shutdown_) {
                throw std::runtime_error("ThreadPool is shutdown");
            }
            
            // Wrap function to set promise
            auto wrapped_func = [func = std::move(func), promise]() mutable {
                try {
                    if constexpr (std::is_same_v<ResultType, void>) {
                        func();
                        promise->set_value();
                    } else {
                        promise->set_value(func());
                    }
                } catch (...) {
                    promise->set_exception(std::current_exception());
                }
            };
            
            task_queue_.push({std::move(wrapped_func), priority});
            pending_tasks_++;
        }
        
        condition_.notify_one();
        return future;
    }
    
    // Schedule void task (helper)
    VoidTaskResult schedule_void(std::function<void()> func,
                                 TaskPriority priority = TaskPriority::NORMAL) {
        return schedule<void>(std::move(func), priority);
    }
    
    // Wait for all pending tasks
    void wait_all() override;
    
    // Shutdown pool (graceful - waits for current tasks)
    void shutdown() override;
    
    // Shutdown immediately (doesn't wait)
    void shutdown_immediate();
    
    // Get number of active workers
    size_t active_workers() const override { return workers_.size(); }
    
    // Get number of pending tasks
    size_t pending_tasks() const override {
        std::lock_guard<std::mutex> lock(queue_mutex_);
        return pending_tasks_;
    }
    
    // Get statistics
    size_t completed_tasks() const { return completed_tasks_.load(); }
    size_t failed_tasks() const { return failed_tasks_.load(); }
    
private:
    // Task entry in queue
    struct TaskEntry {
        std::function<void()> function;
        TaskPriority priority;
        
        bool operator>(const TaskEntry& other) const {
            return priority > other.priority; // Higher priority first (greater = higher)
        }
        
        bool operator<(const TaskEntry& other) const {
            return priority < other.priority; // For priority_queue
        }
    };
    
    std::vector<std::thread> workers_;
    // Priority queue with greater comparator (higher priority = lower number = higher priority)
    std::priority_queue<TaskEntry, std::vector<TaskEntry>, std::greater<TaskEntry>> task_queue_;
    mutable std::mutex queue_mutex_;
    std::condition_variable condition_;
    
    std::atomic<bool> shutdown_;
    std::atomic<size_t> pending_tasks_;
    std::atomic<size_t> completed_tasks_;
    std::atomic<size_t> failed_tasks_;
    
    // Worker thread function
    void worker_loop();
};

/**
 * Global thread pool instance
 * 
 * Сингелтон за глобален thread pool
 */
class GlobalThreadPool {
public:
    static ThreadPool& instance(size_t num_workers = std::thread::hardware_concurrency()) {
        static ThreadPool pool(num_workers);
        return pool;
    }
    
private:
    GlobalThreadPool() = delete;
};

} // namespace parallel
} // namespace zhar

#endif // ZHAR_THREAD_POOL_H

