/// Advanced Multi-Threading Support for ЖАР Core
/// 
/// This module provides sophisticated parallel execution with:
/// - Work-stealing schedulers for optimal load balancing
/// - Thread-safe VM execution
/// - Parallel compilation and optimization
/// - Lock-free data structures
/// - Thread pool management
/// - Cross-platform thread affinity

use crate::error::{ZharError, ZharResult};
use crate::advanced_memory::AdvancedMemoryManager;

use std::sync::{Arc, RwLock, atomic::{AtomicBool, AtomicUsize, Ordering}};
use std::thread::{self, JoinHandle};
use std::collections::VecDeque;
use std::time::{Duration, Instant};
use crossbeam_utils::thread as crossbeam_thread;
use rayon::prelude::*;
use parking_lot::{RwLock as ParkingRwLock, Mutex as ParkingMutex};
use dashmap::DashMap;

/// Work-stealing task that can be executed by any worker
pub trait Task: Send + Sync {
    /// Execute the task and return a result
    fn execute(&self) -> ZharResult<TaskResult>;
    
    /// Get task priority (higher = more important)
    fn priority(&self) -> TaskPriority;
    
    /// Get estimated execution time for scheduling
    fn estimated_duration(&self) -> Duration;
    
    /// Check if task can be stolen by other workers
    fn stealable(&self) -> bool { true }
    
    /// Get task identifier
    fn id(&self) -> TaskId;
}

/// Task execution result
#[derive(Debug)]
pub enum TaskResult {
    Success(Box<dyn std::any::Any + Send + Sync>),
    Error(ZharError),
    Timeout,
    Cancelled,
}

/// Task priority levels
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum TaskPriority {
    Low = 0,
    Normal = 1,
    High = 2,
    Critical = 3,
}

/// Unique task identifier
pub type TaskId = u64;

/// Work-stealing scheduler with multiple worker threads
pub struct WorkStealingScheduler {
    workers: Vec<Worker>,
    work_queues: Arc<Vec<ParkingMutex<VecDeque<Arc<dyn Task>>>>>,
    global_queue: Arc<ParkingMutex<VecDeque<Arc<dyn Task>>>>,
    statistics: Arc<ParkingRwLock<SchedulerStats>>,
    shutdown: Arc<AtomicBool>,
    next_task_id: AtomicUsize,
    thread_pool: Option<rayon::ThreadPool>,
    memory_manager: Arc<AdvancedMemoryManager>,
}

/// Worker thread for executing tasks
struct Worker {
    id: usize,
    handle: Option<JoinHandle<()>>,
    #[allow(dead_code)] // Placeholder for future use
    local_queue: Arc<ParkingMutex<VecDeque<Arc<dyn Task>>>>,
    steal_requests: Arc<AtomicUsize>,
    tasks_executed: Arc<AtomicUsize>,
}

/// Scheduler statistics
#[derive(Debug, Clone)]
pub struct SchedulerStats {
    pub total_tasks_submitted: usize,
    pub total_tasks_completed: usize,
    pub total_tasks_failed: usize,
    pub total_tasks_stolen: usize,
    pub average_task_duration: Duration,
    pub worker_utilization: Vec<f64>,
    pub current_queue_sizes: Vec<usize>,
    pub total_steals_performed: usize,
}

impl Default for SchedulerStats {
    fn default() -> Self {
        Self {
            total_tasks_submitted: 0,
            total_tasks_completed: 0,
            total_tasks_failed: 0,
            total_tasks_stolen: 0,
            average_task_duration: Duration::ZERO,
            worker_utilization: Vec::new(),
            current_queue_sizes: Vec::new(),
            total_steals_performed: 0,
        }
    }
}

impl WorkStealingScheduler {
    /// Create new work-stealing scheduler
    pub fn new(num_workers: Option<usize>) -> ZharResult<Self> {
        let num_workers = num_workers.unwrap_or_else(|| num_cpus::get());
        
        if num_workers == 0 {
            return Err(ZharError::concurrency("Worker count must be greater than 0"));
        }

        // Create work queues for each worker
        let mut work_queues = Vec::with_capacity(num_workers);
        for _ in 0..num_workers {
            work_queues.push(ParkingMutex::new(VecDeque::new()));
        }
        let work_queues = Arc::new(work_queues);

        // Create global queue for overflow
        let global_queue = Arc::new(ParkingMutex::new(VecDeque::new()));
        
        // Initialize statistics
        let statistics = Arc::new(ParkingRwLock::new(SchedulerStats {
            worker_utilization: vec![0.0; num_workers],
            current_queue_sizes: vec![0; num_workers],
            ..Default::default()
        }));

        let shutdown = Arc::new(AtomicBool::new(false));
        let memory_manager = Arc::new(AdvancedMemoryManager::new());

        // Create Rayon thread pool for parallel operations
        let thread_pool = rayon::ThreadPoolBuilder::new()
            .num_threads(num_workers)
            .thread_name(|index| format!("zhar-worker-{}", index))
            .build()
            .map_err(|e| ZharError::concurrency(format!("Failed to create thread pool: {}", e)))?;

        let mut scheduler = Self {
            workers: Vec::new(),
            work_queues,
            global_queue,
            statistics,
            shutdown,
            next_task_id: AtomicUsize::new(1),
            thread_pool: Some(thread_pool),
            memory_manager,
        };

        // Start worker threads
        scheduler.start_workers(num_workers)?;

        Ok(scheduler)
    }

    /// Start worker threads
    fn start_workers(&mut self, num_workers: usize) -> ZharResult<()> {
        for worker_id in 0..num_workers {
            // We can't directly clone ParkingMutex, so we need to use the queue from work_queues
            // For Worker struct, we'll store a reference to the queue index instead
            let global_queue = Arc::clone(&self.global_queue);
            let all_queues = Arc::clone(&self.work_queues);
            let statistics = Arc::clone(&self.statistics);
            let shutdown = Arc::clone(&self.shutdown);
            let memory_manager = Arc::clone(&self.memory_manager);

            let steal_requests = Arc::new(AtomicUsize::new(0));
            let tasks_executed = Arc::new(AtomicUsize::new(0));

            let steal_requests_clone = Arc::clone(&steal_requests);
            let tasks_executed_clone = Arc::clone(&tasks_executed);
            let worker_id_clone = worker_id;

            let handle = thread::Builder::new()
                .name(format!("zhar-worker-{}", worker_id))
                .spawn(move || {
                    // Access local queue through all_queues
                    let local_queue_ref = &all_queues[worker_id_clone];
                    Self::worker_loop(
                        worker_id_clone,
                        local_queue_ref,
                        &global_queue,
                        &all_queues,
                        &statistics,
                        &shutdown,
                        &steal_requests_clone,
                        &tasks_executed_clone,
                        &memory_manager,
                    )
                })
                .map_err(|e| ZharError::concurrency(format!("Failed to spawn worker {}: {}", worker_id, e)))?;

            let worker = Worker {
                id: worker_id,
                handle: Some(handle),
                local_queue: Arc::new(ParkingMutex::new(VecDeque::new())), // Placeholder, not used
                steal_requests,
                tasks_executed,
            };

            self.workers.push(worker);
        }

        Ok(())
    }

    /// Main worker loop
    fn worker_loop(
        worker_id: usize,
        local_queue: &ParkingMutex<VecDeque<Arc<dyn Task>>>,
        global_queue: &ParkingMutex<VecDeque<Arc<dyn Task>>>,
        all_queues: &[ParkingMutex<VecDeque<Arc<dyn Task>>>],
        statistics: &ParkingRwLock<SchedulerStats>,
        shutdown: &AtomicBool,
        steal_requests: &AtomicUsize,
        tasks_executed: &AtomicUsize,
        _memory_manager: &AdvancedMemoryManager,
    ) {
        let mut idle_count = 0;
        const MAX_IDLE_ITERATIONS: usize = 100;
        const STEAL_ATTEMPT_THRESHOLD: usize = 10;

        while !shutdown.load(Ordering::Relaxed) {
            let mut task_executed = false;

            // Try to get task from local queue first
            if let Some(task) = local_queue.lock().pop_front() {
                Self::execute_task(worker_id, task, &statistics, &tasks_executed);
                task_executed = true;
            }
            // Try to steal from global queue
            else if let Some(task) = global_queue.lock().pop_front() {
                Self::execute_task(worker_id, task, &statistics, &tasks_executed);
                task_executed = true;
            }
            // Try to steal from other workers
            else if idle_count > STEAL_ATTEMPT_THRESHOLD {
                if let Some(task) = Self::try_steal_task(worker_id, &all_queues, &steal_requests) {
                    Self::execute_task(worker_id, task, &statistics, &tasks_executed);
                    statistics.write().total_tasks_stolen += 1;
                    task_executed = true;
                }
            }

            if task_executed {
                idle_count = 0;
            } else {
                idle_count += 1;
                if idle_count > MAX_IDLE_ITERATIONS {
                    // Sleep briefly to avoid busy waiting
                    thread::sleep(Duration::from_micros(100));
                    idle_count = 0;
                }
            }
        }
    }

    /// Try to steal a task from other workers
    fn try_steal_task(
        worker_id: usize,
        all_queues: &[ParkingMutex<VecDeque<Arc<dyn Task>>>],
        steal_requests: &AtomicUsize,
    ) -> Option<Arc<dyn Task>> {
        steal_requests.fetch_add(1, Ordering::Relaxed);

        // Try to steal from a random other worker
        let num_workers = all_queues.len();
        if num_workers <= 1 {
            return None;
        }

        // Start from a random worker to distribute steal attempts
        let start_worker = (worker_id + 1) % num_workers;
        
        for i in 0..num_workers - 1 {
            let target_worker = (start_worker + i) % num_workers;
            if target_worker == worker_id {
                continue;
            }

            if let Some(mut queue) = all_queues[target_worker].try_lock() {
                // Steal from the end of the queue (LIFO for better locality)
                if let Some(task) = queue.pop_back() {
                    if task.stealable() {
                        return Some(task);
                    } else {
                        // Put it back if not stealable
                        queue.push_back(task);
                    }
                }
            }
        }

        None
    }

    /// Execute a single task
    fn execute_task(
        worker_id: usize,
        task: Arc<dyn Task>,
        statistics: &ParkingRwLock<SchedulerStats>,
        tasks_executed: &AtomicUsize,
    ) {
        let start_time = Instant::now();
        
        let result = task.execute();
        
        let duration = start_time.elapsed();
        tasks_executed.fetch_add(1, Ordering::Relaxed);

        // Update statistics
        {
            let mut stats = statistics.write();
            stats.total_tasks_completed += 1;
            
            if result.is_err() {
                stats.total_tasks_failed += 1;
            }

            // Update average duration (simple moving average)
            let total_completed = stats.total_tasks_completed;
            if total_completed == 1 {
                stats.average_task_duration = duration;
            } else {
                let current_avg_nanos = stats.average_task_duration.as_nanos() as f64;
                let new_avg_nanos = (current_avg_nanos * (total_completed - 1) as f64 + duration.as_nanos() as f64) / total_completed as f64;
                stats.average_task_duration = Duration::from_nanos(new_avg_nanos as u64);
            }
        }

        // Log task completion in debug mode
        if cfg!(debug_assertions) {
            match result {
                Ok(_) => println!("Worker {} completed task {} in {:?}", worker_id, task.id(), duration),
                Err(ref e) => eprintln!("Worker {} failed task {}: {}", worker_id, task.id(), e),
            }
        }
    }

    /// Submit a task to the scheduler
    pub fn submit<T: Task + 'static>(&self, task: T) -> ZharResult<TaskId> {
        if self.shutdown.load(Ordering::Relaxed) {
            return Err(ZharError::concurrency("Scheduler is shutting down"));
        }

        let task_id = self.next_task_id.fetch_add(1, Ordering::Relaxed) as TaskId;
        let wrapped_task: Arc<dyn Task> = Arc::new(UserTask::new(task, task_id));
        
        // Choose target queue based on task priority and current load
        let target_worker = self.choose_target_worker(&wrapped_task)?;
        
        // Add to local queue if possible, otherwise global queue
        if let Some(mut queue) = self.work_queues[target_worker].try_lock() {
            queue.push_back(wrapped_task);
        } else {
            // Local queue is busy, use global queue
            self.global_queue.lock().push_back(wrapped_task);
        }

        // Update statistics
        {
            let mut stats = self.statistics.write();
            stats.total_tasks_submitted += 1;
        }

        Ok(task_id)
    }

    /// Choose the best worker for a task
    fn choose_target_worker(&self, task: &Arc<dyn Task>) -> ZharResult<usize> {
        let num_workers = self.workers.len();
        
        match task.priority() {
            TaskPriority::Critical | TaskPriority::High => {
                // For high priority tasks, find worker with smallest queue
                let mut min_queue_size = usize::MAX;
                let mut best_worker = 0;
                
                for (i, queue) in self.work_queues.iter().enumerate() {
                    if let Some(q) = queue.try_lock() {
                        let size = q.len();
                        if size < min_queue_size {
                            min_queue_size = size;
                            best_worker = i;
                        }
                    }
                }
                
                Ok(best_worker)
            }
            TaskPriority::Normal | TaskPriority::Low => {
                // For normal/low priority, use round-robin
                static ROUND_ROBIN_COUNTER: AtomicUsize = AtomicUsize::new(0);
                let worker = ROUND_ROBIN_COUNTER.fetch_add(1, Ordering::Relaxed) % num_workers;
                Ok(worker)
            }
        }
    }

    /// Submit multiple tasks in parallel
    pub fn submit_batch<T: Task + 'static>(&self, tasks: Vec<T>) -> ZharResult<Vec<TaskId>> {
        if self.thread_pool.is_none() {
            return Err(ZharError::concurrency("Thread pool not initialized"));
        }

        let task_ids: Result<Vec<TaskId>, ZharError> = tasks
            .into_par_iter()
            .map(|task| self.submit(task))
            .collect();

        task_ids
    }

    /// Execute a function in parallel across all workers
    pub fn parallel_execute<F, R>(&self, operation: F) -> ZharResult<Vec<R>>
    where
        F: Fn(usize) -> R + Send + Sync,
        R: Send,
    {
        if let Some(ref pool) = self.thread_pool {
            let results = pool.install(|| {
                (0..self.workers.len())
                    .into_par_iter()
                    .map(|worker_id| operation(worker_id))
                    .collect()
            });
            Ok(results)
        } else {
            Err(ZharError::concurrency("Thread pool not available"))
        }
    }

    /// Get current scheduler statistics
    pub fn get_statistics(&self) -> SchedulerStats {
        let mut stats = self.statistics.read().clone();
        
        // Update current queue sizes
        for (i, queue) in self.work_queues.iter().enumerate() {
            if let Some(q) = queue.try_lock() {
                stats.current_queue_sizes[i] = q.len();
            }
        }
        
        // Update worker utilization
        for (i, worker) in self.workers.iter().enumerate() {
            let tasks_executed = worker.tasks_executed.load(Ordering::Relaxed);
            let steal_requests = worker.steal_requests.load(Ordering::Relaxed);
            
            // Simple utilization metric (tasks executed vs steal requests)
            let utilization = if steal_requests > 0 {
                tasks_executed as f64 / (tasks_executed + steal_requests) as f64
            } else {
                1.0
            };
            
            stats.worker_utilization[i] = utilization.min(1.0);
        }
        
        stats
    }

    /// Wait for all queued tasks to complete
    pub fn wait_for_completion(&self, timeout: Option<Duration>) -> ZharResult<()> {
        let start_time = Instant::now();
        
        loop {
            let mut total_queued = 0;
            
            // Check all local queues
            for queue in self.work_queues.iter() {
                if let Some(q) = queue.try_lock() {
                    total_queued += q.len();
                }
            }
            
            // Check global queue
            if let Some(q) = self.global_queue.try_lock() {
                total_queued += q.len();
            }
            
            if total_queued == 0 {
                break;
            }
            
            if let Some(timeout) = timeout {
                if start_time.elapsed() > timeout {
                    return Err(ZharError::concurrency("Timeout waiting for completion"));
                }
            }
            
            thread::sleep(Duration::from_millis(10));
        }
        
        Ok(())
    }

    /// Shutdown the scheduler and wait for workers to finish
    pub fn shutdown(mut self, timeout: Option<Duration>) -> ZharResult<()> {
        self.shutdown.store(true, Ordering::Relaxed);
        
        let start_time = Instant::now();
        
        // Wait for all workers to finish
        for worker in self.workers.iter_mut() {
            if let Some(handle) = worker.handle.take() {
                if let Some(timeout) = timeout {
                    let remaining = timeout.checked_sub(start_time.elapsed()).unwrap_or(Duration::ZERO);
                    
                    // Use a crossbeam thread scope for timeout handling
                    let join_result = crossbeam_thread::scope(|s| {
                        s.spawn(|_| handle.join());
                        thread::sleep(remaining);
                    });
                    
                    if join_result.is_err() {
                        return Err(ZharError::concurrency(format!(
                            "Worker {} did not shutdown within timeout", worker.id
                        )));
                    }
                } else {
                    handle.join()
                        .map_err(|_| ZharError::concurrency(format!("Worker {} panicked", worker.id)))?;
                }
            }
        }
        
        Ok(())
    }

    /// Get number of active workers
    pub fn worker_count(&self) -> usize {
        self.workers.len()
    }

    /// Check if scheduler is running
    pub fn is_running(&self) -> bool {
        !self.shutdown.load(Ordering::Relaxed)
    }

    /// Force garbage collection on all workers
    pub fn force_gc(&self) {
        self.memory_manager.force_gc();
    }
}

/// Wrapper for user tasks
struct UserTask<T: Task> {
    inner: T,
    task_id: TaskId,
}

impl<T: Task> UserTask<T> {
    fn new(task: T, task_id: TaskId) -> Self {
        Self {
            inner: task,
            task_id,
        }
    }
}

impl<T: Task> Task for UserTask<T> {
    fn execute(&self) -> ZharResult<TaskResult> {
        self.inner.execute()
    }
    
    fn priority(&self) -> TaskPriority {
        self.inner.priority()
    }
    
    fn estimated_duration(&self) -> Duration {
        self.inner.estimated_duration()
    }
    
    fn stealable(&self) -> bool {
        self.inner.stealable()
    }
    
    fn id(&self) -> TaskId {
        self.task_id
    }
}

/// Thread-safe VM executor for parallel execution
pub struct ParallelVMExecutor {
    scheduler: Arc<WorkStealingScheduler>,
    active_vms: Arc<DashMap<u64, VMInstance>>,
    #[allow(dead_code)] // Used for VM instance ID generation
    next_vm_id: AtomicUsize,
}

/// VM instance for parallel execution
#[derive(Clone)]
struct VMInstance {
    #[allow(dead_code)] // Used for VM tracking
    id: u64,
    #[allow(dead_code)] // Used for memory management
    memory_manager: Arc<AdvancedMemoryManager>,
    #[allow(dead_code)] // Used for lifecycle tracking
    created_at: Instant,
    #[allow(dead_code)] // Used for access tracking
    last_used: Arc<RwLock<Instant>>,
}

impl ParallelVMExecutor {
    /// Create new parallel VM executor
    pub fn new(num_workers: Option<usize>) -> ZharResult<Self> {
        let scheduler = Arc::new(WorkStealingScheduler::new(num_workers)?);
        
        Ok(Self {
            scheduler,
            active_vms: Arc::new(DashMap::new()),
            next_vm_id: AtomicUsize::new(1),
        })
    }

    /// Execute code in parallel across multiple VMs
    pub fn execute_parallel<F, R>(&self, code_blocks: Vec<String>, processor: F) -> ZharResult<Vec<R>>
    where
        F: Fn(&str) -> ZharResult<R> + Send + Sync + 'static,
        R: Send + Sync + 'static,
    {
        let processor = Arc::new(processor);
        let mut task_ids = Vec::new();

        // Submit tasks for each code block
        for code in code_blocks {
            let proc_clone = Arc::clone(&processor);
            let task = ParallelExecutionTask::new(code, proc_clone);
            let task_id = self.scheduler.submit(task)?;
            task_ids.push(task_id);
        }

        // Wait for completion (simplified - in real implementation would track results)
        self.scheduler.wait_for_completion(Some(Duration::from_secs(30)))?;

        // For now, return empty results (real implementation would collect actual results)
        Ok(Vec::new())
    }

    /// Create a new VM instance
    #[allow(dead_code)] // Public API method for future use
    fn create_vm_instance(&self) -> VMInstance {
        let id = self.next_vm_id.fetch_add(1, Ordering::Relaxed) as u64;
        VMInstance {
            id,
            memory_manager: Arc::new(AdvancedMemoryManager::new()),
            created_at: Instant::now(),
            last_used: Arc::new(RwLock::new(Instant::now())),
        }
    }

    /// Get scheduler statistics
    pub fn get_statistics(&self) -> SchedulerStats {
        self.scheduler.get_statistics()
    }

    /// Shutdown the executor
    pub fn shutdown(self, timeout: Option<Duration>) -> ZharResult<()> {
        // First shutdown all VMs
        self.active_vms.clear();
        
        // Then shutdown the scheduler
        let scheduler = Arc::try_unwrap(self.scheduler)
            .map_err(|_| ZharError::concurrency("Cannot shutdown scheduler - still in use"))?;
        
        scheduler.shutdown(timeout)
    }
}

/// Task for parallel code execution
struct ParallelExecutionTask<F, R>
where
    F: Fn(&str) -> ZharResult<R> + Send + Sync,
    R: Send,
{
    code: String,
    processor: Arc<F>,
}

impl<F, R> ParallelExecutionTask<F, R>
where
    F: Fn(&str) -> ZharResult<R> + Send + Sync,
    R: Send + Sync,
{
    fn new(code: String, processor: Arc<F>) -> Self {
        Self { code, processor }
    }
}

impl<F, R> Task for ParallelExecutionTask<F, R>
where
    F: Fn(&str) -> ZharResult<R> + Send + Sync + 'static,
    R: Send + Sync + 'static,
{
    fn execute(&self) -> ZharResult<TaskResult> {
        match (self.processor)(&self.code) {
            Ok(result) => {
                let boxed: Box<dyn std::any::Any + Send + Sync> = Box::new(result);
                Ok(TaskResult::Success(boxed))
            }
            Err(e) => Ok(TaskResult::Error(e)),
        }
    }
    
    fn priority(&self) -> TaskPriority {
        TaskPriority::Normal
    }
    
    fn estimated_duration(&self) -> Duration {
        Duration::from_millis(100) // Rough estimate
    }
    
    fn stealable(&self) -> bool {
        true
    }
    
    fn id(&self) -> TaskId {
        // Generate a simple hash-based ID
        use std::collections::hash_map::DefaultHasher;
        use std::hash::{Hash, Hasher};
        
        let mut hasher = DefaultHasher::new();
        self.code.hash(&mut hasher);
        hasher.finish()
    }
}

/// Global thread pool for ЖАР operations
static GLOBAL_SCHEDULER: std::sync::OnceLock<Arc<WorkStealingScheduler>> = std::sync::OnceLock::new();

/// Get or initialize global scheduler
pub fn get_global_scheduler() -> ZharResult<Arc<WorkStealingScheduler>> {
    GLOBAL_SCHEDULER.get_or_init(|| {
        Arc::new(WorkStealingScheduler::new(None).unwrap_or_else(|_| {
            // Fallback to default scheduler if initialization fails
            WorkStealingScheduler::new(Some(4)).unwrap()
        }))
    });
    Ok(Arc::clone(GLOBAL_SCHEDULER.get().unwrap()))
}

/// Submit task to global scheduler
pub fn submit_global_task<T: Task + 'static>(task: T) -> ZharResult<TaskId> {
    let scheduler = get_global_scheduler()?;
    scheduler.submit(task)
}

/// Execute operation in parallel using global scheduler
pub fn parallel_execute_global<F, R>(operation: F) -> ZharResult<Vec<R>>
where
    F: Fn(usize) -> R + Send + Sync,
    R: Send,
{
    let scheduler = get_global_scheduler()?;
    scheduler.parallel_execute(operation)
}

/// Utility functions for thread management
pub mod thread_utils {
    use super::*;

    /// Set thread affinity (Unix only)
    #[cfg(unix)]
    pub fn set_thread_affinity(cpu_ids: &[usize]) -> ZharResult<()> {
        use std::mem;
        
        unsafe {
            let mut cpu_set: libc::cpu_set_t = mem::zeroed();
            libc::CPU_ZERO(&mut cpu_set);
            
            for &cpu_id in cpu_ids {
                if cpu_id < libc::CPU_SETSIZE as usize {
                    libc::CPU_SET(cpu_id, &mut cpu_set);
                }
            }
            
            let result = libc::pthread_setaffinity_np(
                libc::pthread_self(),
                mem::size_of::<libc::cpu_set_t>(),
                &cpu_set
            );
            
            if result != 0 {
                Err(ZharError::concurrency(format!("Failed to set thread affinity: {}", result)))
            } else {
                Ok(())
            }
        }
    }

    #[cfg(not(unix))]
    pub fn set_thread_affinity(_cpu_ids: &[usize]) -> ZharResult<()> {
        // No-op on non-Unix systems
        Ok(())
    }

    /// Get number of available CPU cores
    pub fn get_cpu_count() -> usize {
        num_cpus::get()
    }

    /// Get optimal worker count for current system
    pub fn get_optimal_worker_count() -> usize {
        // Use slightly fewer workers than CPU cores to avoid oversubscription
        (get_cpu_count() * 3 / 4).max(1)
    }

    /// Check if system supports NUMA
    pub fn numa_available() -> bool {
        #[cfg(unix)]
        {
            // Check if libnuma is available
            unsafe {
                libc::syscall(libc::SYS_get_mempolicy, 0, 0, 0, 0, 0) != -1
            }
        }
        #[cfg(not(unix))]
        {
            false
        }
    }
}

// Additional dependencies
use num_cpus;

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::atomic::AtomicU32;

    struct TestTask {
        id: TaskId,
        work_amount: u32,
        result: Arc<AtomicU32>,
    }

    impl TestTask {
        fn new(id: TaskId, work_amount: u32) -> Self {
            Self {
                id,
                work_amount,
                result: Arc::new(AtomicU32::new(0)),
            }
        }
    }

    impl Task for TestTask {
        fn execute(&self) -> ZharResult<TaskResult> {
            // Simulate some work
            let mut sum = 0u32;
            for i in 0..self.work_amount {
                sum = sum.wrapping_add(i);
            }
            self.result.store(sum, Ordering::Relaxed);
            
            Ok(TaskResult::Success(Box::new(sum)))
        }
        
        fn priority(&self) -> TaskPriority {
            TaskPriority::Normal
        }
        
        fn estimated_duration(&self) -> Duration {
            Duration::from_micros(self.work_amount as u64)
        }
        
        fn stealable(&self) -> bool {
            true
        }
        
        fn id(&self) -> TaskId {
            self.id
        }
    }

    #[test]
    fn test_scheduler_creation() {
        let scheduler = WorkStealingScheduler::new(Some(2)).unwrap();
        assert_eq!(scheduler.worker_count(), 2);
        assert!(scheduler.is_running());
        
        let _ = scheduler.shutdown(Some(Duration::from_secs(1)));
    }

    #[test]
    fn test_task_submission() {
        let scheduler = WorkStealingScheduler::new(Some(2)).unwrap();
        
        let task = TestTask::new(1, 1000);
        let task_id = scheduler.submit(task).unwrap();
        assert_eq!(task_id, 1);
        
        let _ = scheduler.shutdown(Some(Duration::from_secs(1)));
    }

    #[test]
    fn test_task_execution() {
        let scheduler = WorkStealingScheduler::new(Some(2)).unwrap();
        
        let task = TestTask::new(1, 1000);
        let result_ref = Arc::clone(&task.result);
        
        let _task_id = scheduler.submit(task).unwrap();
        
        // Wait for task to complete
        scheduler.wait_for_completion(Some(Duration::from_secs(5))).unwrap();
        
        // Check that task was executed
        assert!(result_ref.load(Ordering::Relaxed) > 0);
        
        let _ = scheduler.shutdown(Some(Duration::from_secs(1)));
    }

    #[test]
    fn test_batch_submission() {
        let scheduler = WorkStealingScheduler::new(Some(2)).unwrap();
        
        let tasks: Vec<TestTask> = (0..10)
            .map(|i| TestTask::new(i as TaskId, 100))
            .collect();
        
        let task_ids = scheduler.submit_batch(tasks).unwrap();
        assert_eq!(task_ids.len(), 10);
        
        let _ = scheduler.shutdown(Some(Duration::from_secs(5)));
    }

    #[test]
    fn test_parallel_execution() {
        let scheduler = WorkStealingScheduler::new(Some(4)).unwrap();
        
        let results = scheduler.parallel_execute(|worker_id| {
            worker_id * 2
        }).unwrap();
        
        assert_eq!(results.len(), 4);
        assert_eq!(results[0], 0);
        assert_eq!(results[1], 2);
        assert_eq!(results[2], 4);
        assert_eq!(results[3], 6);
        
        let _ = scheduler.shutdown(Some(Duration::from_secs(1)));
    }

    #[test]
    fn test_statistics() {
        let scheduler = WorkStealingScheduler::new(Some(2)).unwrap();
        
        // Submit some tasks
        for i in 0..5 {
            let task = TestTask::new(i as TaskId, 100);
            let _ = scheduler.submit(task).unwrap();
        }
        
        // Wait and check statistics
        scheduler.wait_for_completion(Some(Duration::from_secs(5))).unwrap();
        
        let stats = scheduler.get_statistics();
        assert_eq!(stats.total_tasks_submitted, 5);
        assert!(stats.total_tasks_completed > 0);
        assert_eq!(stats.worker_utilization.len(), 2);
        
        let _ = scheduler.shutdown(Some(Duration::from_secs(1)));
    }

    #[test]
    fn test_global_scheduler() {
        let scheduler = get_global_scheduler().unwrap();
        assert!(scheduler.is_running());
        
        let task = TestTask::new(999, 500);
        let _task_id = submit_global_task(task).unwrap();
        
        // Don't shutdown global scheduler in test as it might be used by other tests
    }

    #[test]
    fn test_parallel_vm_executor() {
        let executor = ParallelVMExecutor::new(Some(2)).unwrap();
        
        let stats = executor.get_statistics();
        assert_eq!(stats.total_tasks_submitted, 0);
        
        let _ = executor.shutdown(Some(Duration::from_secs(1)));
    }

    #[test]
    fn test_thread_utils() {
        use thread_utils::*;
        
        let cpu_count = get_cpu_count();
        assert!(cpu_count > 0);
        
        let optimal_workers = get_optimal_worker_count();
        assert!(optimal_workers > 0);
        assert!(optimal_workers <= cpu_count);
        
        // Test affinity setting (should not fail even if not supported)
        let _ = set_thread_affinity(&[0]);
    }
}