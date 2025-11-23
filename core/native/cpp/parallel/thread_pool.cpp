/**
 * ЖАР C++ Core - Thread Pool Implementation
 */

#include "thread_pool.h"
#include <algorithm>
#include <iostream>

namespace zhar {
namespace parallel {

ThreadPool::ThreadPool(size_t num_workers)
    : shutdown_(false),
      pending_tasks_(0),
      completed_tasks_(0),
      failed_tasks_(0) {
    
    if (num_workers == 0) {
        num_workers = std::thread::hardware_concurrency();
        if (num_workers == 0) {
            num_workers = 1; // Fallback to single thread
        }
    }
    
    workers_.reserve(num_workers);
    for (size_t i = 0; i < num_workers; ++i) {
        workers_.emplace_back(&ThreadPool::worker_loop, this);
    }
}

ThreadPool::~ThreadPool() {
    shutdown();
}

void ThreadPool::worker_loop() {
    while (true) {
        TaskEntry task;
        
        {
            std::unique_lock<std::mutex> lock(queue_mutex_);
            
            // Wait for tasks or shutdown
            condition_.wait(lock, [this] {
                return !task_queue_.empty() || shutdown_;
            });
            
            // Check for shutdown
            if (shutdown_ && task_queue_.empty()) {
                break;
            }
            
            // Get task from queue
            if (!task_queue_.empty()) {
                task = task_queue_.top();
                task_queue_.pop();
            } else {
                continue;
            }
        }
        
        // Execute task
        try {
            task.function();
            completed_tasks_++;
        } catch (...) {
            failed_tasks_++;
            // Exception is already set in promise by wrapped function
        }
        
        pending_tasks_--;
    }
}

void ThreadPool::wait_all() {
    while (pending_tasks() > 0) {
        std::this_thread::sleep_for(std::chrono::milliseconds(10));
    }
}

void ThreadPool::shutdown() {
    {
        std::lock_guard<std::mutex> lock(queue_mutex_);
        shutdown_ = true;
    }
    
    condition_.notify_all();
    
    // Wait for all workers to finish
    for (auto& worker : workers_) {
        if (worker.joinable()) {
            worker.join();
        }
    }
}

void ThreadPool::shutdown_immediate() {
    shutdown();
}

} // namespace parallel
} // namespace zhar







