# Async/Parallelism Optimization Guide

This guide explains how to use optimized async/parallelism features in the ЖАР Rust Core.

## Table of Contents

1. [Bounded Channels with Backpressure](#bounded-channels-with-backpressure)
2. [CPU Worker Pool](#cpu-worker-pool)
3. [Cancellation and Timeouts](#cancellation-and-timeouts)
4. [Concurrent Execution](#concurrent-execution)
5. [Best Practices](#best-practices)

## Bounded Channels with Backpressure

Bounded channels prevent unbounded memory growth by limiting channel capacity.

### Basic Usage

```rust
use zhar_core::async_optimized::BoundedChannel;

// Create channel with capacity of 100
let channel = BoundedChannel::new(100);
let sender = channel.sender();

// Send with backpressure
sender.send(value).await?;

// Receive with timeout
let value = channel.recv_timeout(Duration::from_secs(5)).await;
```

### Backpressure Handling

When channel is full, `send()` will wait until space is available:

```rust
// This will block if channel is full
channel.send(value).await?;

// Or use try_send for non-blocking
match channel.try_send(value) {
    Ok(()) => println!("Sent immediately"),
    Err(mpsc::error::TrySendError::Full(_)) => {
        // Channel is full, handle backpressure
        println!("Channel full, waiting...");
        channel.send(value).await?;
    }
    Err(e) => return Err(e.into()),
}
```

## CPU Worker Pool

Separate worker pool for CPU-intensive tasks prevents blocking the async runtime.

### Basic Usage

```rust
use zhar_core::async_optimized::CpuWorkerPool;

let pool = CpuWorkerPool::new(4); // 4 workers

// Execute CPU-intensive task
let result = pool.spawn_blocking(|| {
    // CPU-intensive work
    let mut sum = 0;
    for i in 0..1000000 {
        sum += i;
    }
    sum
}).await?;
```

### With Timeout

```rust
let result = pool.spawn_blocking_timeout(
    || {
        // CPU-intensive work
        heavy_computation()
    },
    Duration::from_secs(10),
).await?;
```

### Using AsyncTaskExecutor

```rust
use zhar_core::async_optimized::AsyncTaskExecutor;

let executor = AsyncTaskExecutor::new(
    4, // CPU workers
    Duration::from_secs(30), // Default timeout
);

// Execute CPU-intensive task
let result = executor.execute_cpu(|| {
    heavy_computation()
}).await?;

// With custom timeout
let result = executor.execute_cpu_timeout(
    || heavy_computation(),
    Some(Duration::from_secs(5)),
).await?;
```

## Cancellation and Timeouts

### Cancellable Tasks

```rust
use zhar_core::async_optimized::CancellableTask;
use tokio_util::sync::CancellationToken;

let token = CancellationToken::new();
let task = CancellableTask::new(
    async {
        // Long-running task
        tokio::time::sleep(Duration::from_secs(60)).await;
        Ok(42)
    },
    token.clone(),
);

// Cancel if needed
task.cancel();

// Wait for result
let result = task.await_result().await?;
```

### Timeouts

```rust
use zhar_core::async_optimized::AsyncTaskExecutor;

let executor = AsyncTaskExecutor::new(4, Duration::from_secs(30));

// Execute with timeout
let result = executor.execute_timeout(
    async {
        // Task that might take too long
        tokio::time::sleep(Duration::from_secs(60)).await;
        Ok(42)
    },
    Some(Duration::from_secs(5)), // 5 second timeout
).await?;
```

### Using select! for Multiple Futures

```rust
use tokio::select;

let result = select! {
    result = task1() => result,
    result = task2() => result,
    _ = tokio::time::sleep(Duration::from_secs(5)) => {
        Err(ZharError::concurrency("Timeout".to_string()))
    }
};
```

## Concurrent Execution

### Execute Multiple Tasks Concurrently

```rust
use zhar_core::async_optimized::execute_concurrent;

let tasks = vec![
    async { task1().await },
    async { task2().await },
    async { task3().await },
];

let results = execute_concurrent(tasks).await;
```

### With Timeout

```rust
use zhar_core::async_optimized::execute_concurrent_timeout;

let results = execute_concurrent_timeout(
    tasks,
    Duration::from_secs(10),
).await;
```

### Select First Completed

```rust
use zhar_core::async_optimized::select_first;

let result = select_first(vec![
    async { task1().await },
    async { task2().await },
    async { task3().await },
]).await?;
```

## Best Practices

### 1. Use Bounded Channels for Backpressure

Always use bounded channels to prevent unbounded memory growth:

```rust
// Good: bounded channel
let channel = BoundedChannel::new(100);

// Avoid: unbounded channel
let (tx, rx) = mpsc::unbounded_channel();
```

### 2. Use CPU Worker Pool for Blocking Tasks

Use `spawn_blocking` for CPU-intensive tasks:

```rust
// Good: CPU worker pool
let result = pool.spawn_blocking(|| {
    cpu_intensive_task()
}).await?;

// Avoid: blocking async runtime
let result = async {
    cpu_intensive_task() // Blocks async runtime!
}.await;
```

### 3. Always Set Timeouts

Always set timeouts for async operations:

```rust
// Good: with timeout
let result = executor.execute_timeout(
    async_task(),
    Some(Duration::from_secs(10)),
).await?;

// Avoid: no timeout
let result = async_task().await?;
```

### 4. Use Cancellation Tokens

Use cancellation tokens for long-running tasks:

```rust
let token = CancellationToken::new();
let task = CancellableTask::new(
    long_running_task(),
    token.clone(),
);

// Cancel if needed
if should_cancel {
    task.cancel();
}
```

### 5. Use select! for Multiple Futures

Use `select!` to wait for the first completed future:

```rust
let result = select! {
    result = task1() => result,
    result = task2() => result,
    _ = timeout(Duration::from_secs(5)) => {
        Err(ZharError::concurrency("Timeout".to_string()))
    }
};
```

### 6. Prefer Concurrent Execution

Execute independent tasks concurrently:

```rust
// Good: concurrent execution
let results = execute_concurrent(tasks).await;

// Avoid: sequential execution
let mut results = Vec::new();
for task in tasks {
    results.push(task.await?);
}
```

## Examples

### Producer-Consumer with Backpressure

```rust
use zhar_core::async_optimized::BoundedChannel;

let channel = BoundedChannel::new(100);
let sender = channel.sender();

// Producer
tokio::spawn(async move {
    for i in 0..1000 {
        sender.send(i).await.unwrap();
    }
});

// Consumer
let mut receiver = channel.receiver();
while let Some(value) = receiver.recv().await {
    process(value).await;
}
```

### CPU-Intensive Task with Timeout

```rust
use zhar_core::async_optimized::AsyncTaskExecutor;

let executor = AsyncTaskExecutor::new(4, Duration::from_secs(30));

let result = executor.execute_cpu_timeout(
    || {
        // Heavy computation
        let mut sum = 0;
        for i in 0..100000000 {
            sum += i;
        }
        sum
    },
    Some(Duration::from_secs(5)),
).await?;
```

### Cancellable Long-Running Task

```rust
use zhar_core::async_optimized::CancellableTask;
use tokio_util::sync::CancellationToken;

let token = CancellationToken::new();
let task = CancellableTask::new(
    async {
        loop {
            tokio::select! {
                _ = tokio::time::sleep(Duration::from_secs(1)) => {
                    // Do work
                }
                _ = token.cancelled() => {
                    break;
                }
            }
        }
        Ok(())
    },
    token.clone(),
);

// Cancel after 10 seconds
tokio::spawn(async move {
    tokio::time::sleep(Duration::from_secs(10)).await;
    task.cancel();
});

let result = task.await_result().await?;
```

## Further Reading

- [Tokio Documentation](https://tokio.rs/)
- [Tokio Channels Guide](https://tokio.rs/tokio/tutorial/channels)
- [Tokio Spawn Blocking](https://docs.rs/tokio/latest/tokio/task/fn.spawn_blocking.html)
- [Tokio Select](https://docs.rs/tokio/latest/tokio/macro.select.html)
- [CancellationToken](https://docs.rs/tokio-util/latest/tokio_util/sync/struct.CancellationToken.html)

