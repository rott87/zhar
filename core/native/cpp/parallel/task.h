/**
 * ЖАР C++ Core - Task System
 * 
 * Task abstraction за паралелно изпълнение
 */

#ifndef ZHAR_TASK_H
#define ZHAR_TASK_H

#include <functional>
#include <future>
#include <memory>
#include <exception>
#include <stdexcept>

namespace zhar {
namespace parallel {

// Task result type
template<typename T>
using TaskResult = std::future<T>;

// Void task result
using VoidTaskResult = std::future<void>;

// Task priority levels
enum class TaskPriority {
    LOW = 0,
    NORMAL = 1,
    HIGH = 2,
    CRITICAL = 3
};

// Task state
enum class TaskState {
    PENDING,
    RUNNING,
    COMPLETED,
    FAILED,
    CANCELLED
};

/**
 * Task wrapper
 * 
 * Опаковка за функции/лямбди за изпълнение в thread pool
 */
template<typename ResultType>
class Task {
public:
    using FunctionType = std::function<ResultType()>;
    using ResultFuture = std::future<ResultType>;
    
    Task(FunctionType func, TaskPriority priority = TaskPriority::NORMAL)
        : function_(std::move(func)), priority_(priority), state_(TaskState::PENDING) {}
    
    // Non-copyable
    Task(const Task&) = delete;
    Task& operator=(const Task&) = delete;
    
    // Moveable
    Task(Task&&) = default;
    Task& operator=(Task&&) = default;
    
    // Execute task
    ResultType execute() {
        state_ = TaskState::RUNNING;
        try {
            ResultType result = function_();
            state_ = TaskState::COMPLETED;
            return result;
        } catch (...) {
            state_ = TaskState::FAILED;
            exception_ptr_ = std::current_exception();
            throw;
        }
    }
    
    // Get state
    TaskState state() const { return state_; }
    TaskPriority priority() const { return priority_; }
    
    // Get exception if failed
    std::exception_ptr exception() const { return exception_ptr_; }
    
private:
    FunctionType function_;
    TaskPriority priority_;
    TaskState state_;
    std::exception_ptr exception_ptr_;
};

/**
 * Task scheduler interface
 * 
 * Абстракция за планиране и изпълнение на задачи
 */
class ITaskScheduler {
public:
    virtual ~ITaskScheduler() = default;
    
    // Wait for all pending tasks
    virtual void wait_all() = 0;
    
    // Shutdown scheduler
    virtual void shutdown() = 0;
    
    // Get number of active workers
    virtual size_t active_workers() const = 0;
    
    // Get number of pending tasks
    virtual size_t pending_tasks() const = 0;
};

} // namespace parallel
} // namespace zhar

#endif // ZHAR_TASK_H

