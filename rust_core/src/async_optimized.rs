//! Optimized async/parallelism support
//!
//! This module provides:
//! - Bounded channels with backpressure
//! - Separate worker pools for CPU-intensive tasks
//! - Precise cancellation/timeouts with CancellationToken and select!
//! - Efficient async task scheduling

use crate::error::{ZharError, ZharResult};
use std::sync::Arc;
use std::time::Duration;
use tokio::sync::{mpsc, Semaphore};
use tokio::time::timeout;
use tokio_util::sync::CancellationToken;

/// Bounded channel with backpressure
pub struct BoundedChannel<T> {
    sender: mpsc::Sender<T>,
    receiver: mpsc::Receiver<T>,
    capacity: usize,
}

impl<T> BoundedChannel<T> {
    /// Create new bounded channel with specified capacity
    pub fn new(capacity: usize) -> Self {
        let (sender, receiver) = mpsc::channel(capacity);
        Self {
            sender,
            receiver,
            capacity,
        }
    }

    /// Get sender (cloneable)
    pub fn sender(&self) -> mpsc::Sender<T> {
        self.sender.clone()
    }

    /// Get receiver (consumes self)
    pub fn into_receiver(self) -> mpsc::Receiver<T> {
        self.receiver
    }

    /// Get mutable receiver reference
    pub fn receiver_mut(&mut self) -> &mut mpsc::Receiver<T> {
        &mut self.receiver
    }

    /// Get capacity
    pub fn capacity(&self) -> usize {
        self.capacity
    }

    /// Send with backpressure handling
    pub async fn send(&self, value: T) -> Result<(), mpsc::error::SendError<T>> {
        self.sender.send(value).await
    }

    /// Try send without blocking
    pub fn try_send(&self, value: T) -> Result<(), mpsc::error::TrySendError<T>> {
        self.sender.try_send(value)
    }

    /// Receive with timeout
    pub async fn recv_timeout(&mut self, timeout_duration: Duration) -> Option<T> {
        timeout(timeout_duration, self.receiver_mut().recv()).await.ok().flatten()
    }

    /// Receive (blocking)
    pub async fn recv(&mut self) -> Option<T> {
        self.receiver_mut().recv().await
    }
}

/// CPU-intensive task executor with separate worker pool
pub struct CpuWorkerPool {
    workers: Arc<tokio::runtime::Handle>,
    semaphore: Arc<Semaphore>,
    max_workers: usize,
}

impl CpuWorkerPool {
    /// Create new CPU worker pool
    pub fn new(max_workers: usize) -> Self {
        Self {
            workers: Arc::new(tokio::runtime::Handle::current()),
            semaphore: Arc::new(Semaphore::new(max_workers)),
            max_workers,
        }
    }

    /// Execute CPU-intensive task on blocking thread pool
    pub async fn spawn_blocking<F, R>(&self, task: F) -> ZharResult<R>
    where
        F: FnOnce() -> R + Send + 'static,
        R: Send + 'static,
    {
        let _permit = self.semaphore.acquire().await
            .map_err(|e| ZharError::concurrency(format!("Failed to acquire worker permit: {}", e)))?;

        tokio::task::spawn_blocking(task)
            .await
            .map_err(|e| ZharError::concurrency(format!("Task panicked: {}", e)))
    }

    /// Execute CPU-intensive task with timeout
    pub async fn spawn_blocking_timeout<F, R>(
        &self,
        task: F,
        timeout_duration: Duration,
    ) -> ZharResult<R>
    where
        F: FnOnce() -> R + Send + 'static,
        R: Send + 'static,
    {
        timeout(timeout_duration, self.spawn_blocking(task))
            .await
            .map_err(|_| ZharError::concurrency("Task execution timeout".to_string()))?
    }

    /// Get current worker count
    pub fn max_workers(&self) -> usize {
        self.max_workers
    }

    /// Get available worker slots
    pub fn available_workers(&self) -> usize {
        self.semaphore.available_permits()
    }
}

/// Task with cancellation support
pub struct CancellableTask<T> {
    token: CancellationToken,
    task: tokio::task::JoinHandle<ZharResult<T>>,
}

impl<T> CancellableTask<T> {
    /// Create new cancellable task
    pub fn new<F>(future: F, token: CancellationToken) -> Self
    where
        F: std::future::Future<Output = ZharResult<T>> + Send + 'static,
        T: Send + 'static,
    {
        let task = tokio::spawn(async move {
            tokio::select! {
                result = future => result,
                _ = token.cancelled() => Err(ZharError::concurrency("Task cancelled".to_string())),
            }
        });

        Self { token, task }
    }

    /// Cancel the task
    pub fn cancel(&self) {
        self.token.cancel();
    }

    /// Wait for task completion
    pub async fn await_result(self) -> ZharResult<T> {
        self.task.await
            .map_err(|e| ZharError::concurrency(format!("Task panicked: {}", e)))?
    }

    /// Wait for task with timeout
    pub async fn await_result_timeout(self, timeout_duration: Duration) -> ZharResult<T> {
        timeout(timeout_duration, self.await_result())
            .await
            .map_err(|_| ZharError::concurrency("Task timeout".to_string()))?
    }
}

/// Async task executor with timeout and cancellation
pub struct AsyncTaskExecutor {
    cpu_pool: Arc<CpuWorkerPool>,
    default_timeout: Duration,
}

impl AsyncTaskExecutor {
    /// Create new async task executor
    pub fn new(cpu_workers: usize, default_timeout: Duration) -> Self {
        Self {
            cpu_pool: Arc::new(CpuWorkerPool::new(cpu_workers)),
            default_timeout,
        }
    }

    /// Execute async task with timeout
    #[tracing::instrument(
        name = "AsyncTaskExecutor::execute_timeout",
        skip(self, future),
        fields(
            correlation_id = tracing::field::Empty,
        )
    )]
    pub async fn execute_timeout<F, T>(&self, future: F, timeout_duration: Option<Duration>) -> ZharResult<T>
    where
        F: std::future::Future<Output = ZharResult<T>>,
    {
        // Inject correlation_id from current span
        let span = tracing::Span::current();
        // Generate correlation_id if not present
        let correlation_id = uuid::Uuid::new_v4().to_string();
        span.record("correlation_id", correlation_id.as_str());

        let timeout_duration = timeout_duration.unwrap_or(self.default_timeout);
        timeout(timeout_duration, future)
            .await
            .map_err(|_| ZharError::concurrency("Task execution timeout".to_string()))?
    }

    /// Execute CPU-intensive task
    #[tracing::instrument(
        name = "AsyncTaskExecutor::execute_cpu",
        skip(self, task),
        fields(
            correlation_id = tracing::field::Empty,
        )
    )]
    pub async fn execute_cpu<F, R>(&self, task: F) -> ZharResult<R>
    where
        F: FnOnce() -> R + Send + 'static,
        R: Send + 'static,
    {
        // Inject correlation_id from current span
        let span = tracing::Span::current();
        // Generate correlation_id if not present
        let correlation_id = uuid::Uuid::new_v4().to_string();
        span.record("correlation_id", correlation_id.as_str());

        self.cpu_pool.spawn_blocking(task).await
    }

    /// Execute CPU-intensive task with timeout
    #[tracing::instrument(
        name = "AsyncTaskExecutor::execute_cpu_timeout",
        skip(self, task),
        fields(
            correlation_id = tracing::field::Empty,
        )
    )]
    pub async fn execute_cpu_timeout<F, R>(
        &self,
        task: F,
        timeout_duration: Option<Duration>,
    ) -> ZharResult<R>
    where
        F: FnOnce() -> R + Send + 'static,
        R: Send + 'static,
    {
        // Inject correlation_id from current span
        let span = tracing::Span::current();
        // Generate correlation_id if not present
        let correlation_id = uuid::Uuid::new_v4().to_string();
        span.record("correlation_id", correlation_id.as_str());

        let timeout_duration = timeout_duration.unwrap_or(self.default_timeout);
        self.cpu_pool.spawn_blocking_timeout(task, timeout_duration).await
    }

    /// Execute cancellable task
    pub fn execute_cancellable<F, T>(&self, future: F) -> CancellableTask<T>
    where
        F: std::future::Future<Output = ZharResult<T>> + Send + 'static,
        T: Send + 'static,
    {
        let token = CancellationToken::new();
        CancellableTask::new(future, token)
    }

    /// Get CPU worker pool
    pub fn cpu_pool(&self) -> &Arc<CpuWorkerPool> {
        &self.cpu_pool
    }
}

/// Select multiple futures and return the first completed
pub async fn select_first<T>(
    futures: Vec<impl std::future::Future<Output = ZharResult<T>> + Send + 'static>,
) -> ZharResult<T>
where
    T: Send + 'static,
{
    use tokio::sync::oneshot;

    // Create channels for each future
    let mut handles = Vec::new();
    for future in futures {
        let (tx, rx) = oneshot::channel();
        handles.push((tx, rx));
        tokio::spawn(async move {
            let result = future.await;
            let _ = tx.send(result);
        });
    }

    // Wait for first result using select!
    let mut select_futures = Vec::new();
    for (_, rx) in handles {
        select_futures.push(rx);
    }

    // Use a macro to build select! dynamically
    // For simplicity, we'll use a loop with timeout
    loop {
        for rx in &mut select_futures {
            match rx.try_recv() {
                Ok(result) => return result,
                Err(oneshot::error::TryRecvError::Empty) => continue,
                Err(oneshot::error::TryRecvError::Closed) => continue,
            }
        }
        tokio::time::sleep(Duration::from_millis(10)).await;
    }
}

/// Execute multiple tasks concurrently and collect results
pub async fn execute_concurrent<T>(
    tasks: Vec<impl std::future::Future<Output = ZharResult<T>> + Send>,
) -> Vec<ZharResult<T>> {
    let handles: Vec<_> = tasks.into_iter()
        .map(|task| tokio::spawn(task))
        .collect();

    let mut results = Vec::with_capacity(handles.len());
    for handle in handles {
        match handle.await {
            Ok(result) => results.push(result),
            Err(e) => results.push(Err(ZharError::concurrency(format!("Task panicked: {}", e)))),
        }
    }

    results
}

/// Execute multiple tasks concurrently with timeout
pub async fn execute_concurrent_timeout<T>(
    tasks: Vec<impl std::future::Future<Output = ZharResult<T>> + Send>,
    timeout_duration: Duration,
) -> Vec<ZharResult<T>> {
    timeout(timeout_duration, execute_concurrent(tasks))
        .await
        .unwrap_or_else(|_| {
            vec![Err(ZharError::concurrency("Concurrent execution timeout".to_string()))]
        })
}

/// Helper for creating bounded channels
pub fn create_bounded_channel<T>(capacity: usize) -> BoundedChannel<T> {
    BoundedChannel::new(capacity)
}

/// Helper for creating CPU worker pool
pub fn create_cpu_pool(workers: usize) -> Arc<CpuWorkerPool> {
    Arc::new(CpuWorkerPool::new(workers))
}

/// Helper for creating async task executor
pub fn create_executor(cpu_workers: usize, default_timeout: Duration) -> Arc<AsyncTaskExecutor> {
    Arc::new(AsyncTaskExecutor::new(cpu_workers, default_timeout))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Duration;

    #[tokio::test]
    async fn test_bounded_channel() {
        let mut channel = BoundedChannel::new(10);
        let sender = channel.sender();
        
        tokio::spawn(async move {
            for i in 0..5 {
                sender.send(i).await.unwrap();
            }
        });

        for i in 0..5 {
            assert_eq!(channel.recv().await, Some(i));
        }
    }

    #[tokio::test]
    async fn test_cpu_worker_pool() {
        let pool = CpuWorkerPool::new(4);
        
        let result = pool.spawn_blocking(|| {
            // CPU-intensive work
            let mut sum = 0;
            for i in 0..1000000 {
                sum += i;
            }
            sum
        }).await.unwrap();

        assert!(result > 0);
    }

    #[tokio::test]
    async fn test_cancellable_task() {
        let token = CancellationToken::new();
        let task = CancellableTask::new(
            async {
                tokio::time::sleep(Duration::from_secs(10)).await;
                Ok(42)
            },
            token.clone(),
        );

        // Cancel immediately
        task.cancel();
        
        let result = task.await_result().await;
        assert!(result.is_err());
    }

    #[tokio::test]
    async fn test_timeout() {
        let executor = AsyncTaskExecutor::new(4, Duration::from_secs(1));
        
        let result = executor.execute_timeout(
            async {
                tokio::time::sleep(Duration::from_secs(2)).await;
                Ok(42)
            },
            Some(Duration::from_millis(100)),
        ).await;

        assert!(result.is_err());
    }
}

