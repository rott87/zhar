/**
 * ЖАР C++ Core v2 - VM Parallel Execution Implementation
 */

#include "vm_parallel.h"
#include <stdexcept>

namespace zhar {
namespace backend {

ParallelVM::ParallelVM(size_t num_workers)
    : thread_pool_(std::make_unique<parallel::ThreadPool>(num_workers)) {
}

ParallelVM::~ParallelVM() {
    // Thread pool ще се унищожи автоматично и ще изчака всички задачи
    if (thread_pool_) {
        thread_pool_->shutdown();
    }
}

void ParallelVM::execute_parallel(const ir::ZirProgram& program) {
    // За сега използваме стандартното изпълнение
    // В бъдеще може да се добави автоматично разпознаване на паралелни операции
    execute(program);
}

void ParallelVM::execute_parallel_operation(const ir::ZirOp& op) {
    // Placeholder за бъдещи паралелни операции
    // Например: PARALLEL_MAP, PARALLEL_REDUCE, etc.
    // За сега не правим нищо специално
}

} // namespace backend
} // namespace zhar

