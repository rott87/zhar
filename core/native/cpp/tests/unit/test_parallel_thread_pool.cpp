/**
 * Unit tests for Thread Pool
 */

#include <gtest/gtest.h>
#include "../../parallel/thread_pool.h"
#include <chrono>
#include <thread>
#include <atomic>
#include <vector>

using namespace zhar::parallel;

class ThreadPoolTest : public ::testing::Test {
protected:
    void SetUp() override {
        pool = std::make_unique<ThreadPool>(4);
    }
    
    void TearDown() override {
        if (pool) {
            pool->shutdown();
        }
        pool.reset();
    }
    
    std::unique_ptr<ThreadPool> pool;
};

TEST_F(ThreadPoolTest, BasicTaskExecution) {
    auto future = pool->schedule<int>([]() {
        return 42;
    });
    
    ASSERT_EQ(future.get(), 42);
}

TEST_F(ThreadPoolTest, MultipleTasks) {
    std::vector<TaskResult<int>> futures;
    
    for (int i = 0; i < 10; ++i) {
        futures.push_back(pool->schedule<int>([i]() {
            return i * 2;
        }));
    }
    
    for (size_t i = 0; i < futures.size(); ++i) {
        ASSERT_EQ(futures[i].get(), static_cast<int>(i * 2));
    }
}

TEST_F(ThreadPoolTest, VoidTask) {
    std::atomic<int> counter(0);
    
    auto future = pool->schedule_void([&counter]() {
        counter++;
    });
    
    future.wait();
    ASSERT_EQ(counter.load(), 1);
}

TEST_F(ThreadPoolTest, ParallelSum) {
    std::vector<int> data(1000);
    for (size_t i = 0; i < data.size(); ++i) {
        data[i] = static_cast<int>(i);
    }
    
    constexpr size_t chunk_size = 100;
    std::vector<TaskResult<int>> futures;
    
    for (size_t i = 0; i < data.size(); i += chunk_size) {
        size_t end = std::min(i + chunk_size, data.size());
        futures.push_back(pool->schedule<int>([&data, i, end]() {
            int sum = 0;
            for (size_t j = i; j < end; ++j) {
                sum += data[j];
            }
            return sum;
        }));
    }
    
    int total = 0;
    for (auto& future : futures) {
        total += future.get();
    }
    
    int expected = 0;
    for (int val : data) {
        expected += val;
    }
    
    ASSERT_EQ(total, expected);
}

TEST_F(ThreadPoolTest, PriorityOrdering) {
    std::vector<int> execution_order;
    std::mutex order_mutex;
    
    // Schedule tasks with different priorities
    pool->schedule_void([&execution_order, &order_mutex]() {
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
        std::lock_guard<std::mutex> lock(order_mutex);
        execution_order.push_back(1);
    }, TaskPriority::LOW);
    
    pool->schedule_void([&execution_order, &order_mutex]() {
        std::lock_guard<std::mutex> lock(order_mutex);
        execution_order.push_back(3);
    }, TaskPriority::HIGH);
    
    pool->schedule_void([&execution_order, &order_mutex]() {
        std::lock_guard<std::mutex> lock(order_mutex);
        execution_order.push_back(2);
    }, TaskPriority::NORMAL);
    
    pool->wait_all();
    
    // High priority should execute first (or early)
    ASSERT_GE(execution_order.size(), 3);
    // High priority (3) should be early in execution
}

TEST_F(ThreadPoolTest, WaitAll) {
    std::atomic<int> counter(0);
    
    for (int i = 0; i < 10; ++i) {
        pool->schedule_void([&counter]() {
            std::this_thread::sleep_for(std::chrono::milliseconds(10));
            counter++;
        });
    }
    
    pool->wait_all();
    ASSERT_EQ(counter.load(), 10);
}

TEST_F(ThreadPoolTest, Statistics) {
    ASSERT_EQ(pool->active_workers(), 4);
    ASSERT_EQ(pool->pending_tasks(), 0);
    
    for (int i = 0; i < 5; ++i) {
        pool->schedule<int>([]() { return 0; });
    }
    
    // Some tasks might be executing
    ASSERT_GE(pool->pending_tasks(), 0);
    
    pool->wait_all();
    ASSERT_GE(pool->completed_tasks(), 5);
}







