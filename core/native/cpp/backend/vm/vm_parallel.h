/**
 * ЖАР C++ Core v2 - VM Parallel Execution Support
 * 
 * Интеграция на паралелизма в VM за изпълнение на ЖАР задачи
 */

#ifndef ZHAR_VM_PARALLEL_H
#define ZHAR_VM_PARALLEL_H

#include "vm.h"
#include "../../parallel/thread_pool.h"
#include "../../parallel/task.h"
#include "../../parallel/channel.h"
#include <memory>
#include <vector>
#include <future>

namespace zhar {
namespace backend {

/**
 * VM с поддръжка за паралелно изпълнение
 * 
 * Разширява базовия VM с възможности за паралелно изпълнение на задачи
 */
class ParallelVM : public VM {
public:
    explicit ParallelVM(size_t num_workers = std::thread::hardware_concurrency());
    ~ParallelVM();
    
    // Non-copyable
    ParallelVM(const ParallelVM&) = delete;
    ParallelVM& operator=(const ParallelVM&) = delete;
    
    // Moveable
    ParallelVM(ParallelVM&&) = default;
    ParallelVM& operator=(ParallelVM&&) = default;
    
    /**
     * Изпълнява програма с възможност за паралелни задачи
     */
    void execute_parallel(const ir::ZirProgram& program);
    
    /**
     * Създава задача за изпълнение
     * 
     * @param func Функция за изпълнение
     * @param priority Приоритет на задачата
     * @return Future за резултата
     */
    template<typename ResultType>
    parallel::TaskResult<ResultType> create_task(
        std::function<ResultType()> func,
        parallel::TaskPriority priority = parallel::TaskPriority::NORMAL
    ) {
        return thread_pool_->schedule(std::move(func), priority);
    }
    
    /**
     * Създава void задача
     */
    parallel::VoidTaskResult create_void_task(
        std::function<void()> func,
        parallel::TaskPriority priority = parallel::TaskPriority::NORMAL
    ) {
        return thread_pool_->schedule_void(std::move(func), priority);
    }
    
    /**
     * Създава channel за комуникация между задачи
     */
    template<typename T>
    std::shared_ptr<parallel::Channel<T>> create_channel(size_t buffer_size = 0) {
        return std::make_shared<parallel::Channel<T>>(buffer_size);
    }
    
    /**
     * Изчаква всички задачи да завършат
     */
    void wait_all_tasks() {
        if (thread_pool_) {
            thread_pool_->wait_all();
        }
    }
    
    /**
     * Връща thread pool статистики
     */
    struct ThreadPoolStats {
        size_t active_workers;
        size_t pending_tasks;
        size_t completed_tasks;
        size_t failed_tasks;
    };
    
    ThreadPoolStats get_thread_pool_stats() const {
        ThreadPoolStats stats{};
        if (thread_pool_) {
            stats.active_workers = thread_pool_->active_workers();
            stats.pending_tasks = thread_pool_->pending_tasks();
            stats.completed_tasks = thread_pool_->completed_tasks();
            stats.failed_tasks = thread_pool_->failed_tasks();
        }
        return stats;
    }
    
    /**
     * Проверява дали има активни задачи
     */
    bool has_active_tasks() const {
        return thread_pool_ && thread_pool_->pending_tasks() > 0;
    }
    
private:
    std::unique_ptr<parallel::ThreadPool> thread_pool_;
    
    // Паралелни операции
    void execute_parallel_operation(const ir::ZirOp& op);
};

} // namespace backend
} // namespace zhar

#endif // ZHAR_VM_PARALLEL_H

