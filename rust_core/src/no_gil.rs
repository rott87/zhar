//! ЖАР - Архитектура без GIL (Global Interpreter Lock)
//!
//! Този модул документира и имплементира ключовите решения за паралелизъм:
//! - Без GIL - Rust ядро гарантира safety без глобален лок
//! - Истински паралелни нишки - множество нишки изпълняват код едновременно
//! - Async/await модел - за I/O-bound операции
//!
//! # Ключови решения
//!
//! 1. **Без GIL**: Rust ownership системата гарантира memory safety без нужда от GIL
//! 2. **Thread Safety**: `Send` и `Sync` traits гарантират безопасност между нишки
//! 3. **Истински паралелизъм**: Множество нишки могат да изпълняват код едновременно
//! 4. **Async/Await**: За I/O-bound операции, комбинирано с паралелни нишки

use std::sync::{Arc, Mutex};
use std::thread;
#[allow(unused_imports)]
use std::collections::HashMap;

/// Демонстрация на истински паралелизъм без GIL
///
/// В Python, GIL ограничава паралелизма - само една нишка може да изпълнява Python код.
/// В ЖАР, Rust ядрото позволява истински паралелно изпълнение.
pub struct ParallelExecutor {
    #[allow(dead_code)] // Използва се при инициализация на thread pool
    thread_pool_size: usize,
}

impl ParallelExecutor {
    /// Създава нов executor с определен брой нишки
    pub fn new(thread_pool_size: usize) -> Self {
        Self { thread_pool_size }
    }

    /// Изпълнява задачи паралелно (истински паралелизъм)
    ///
    /// В Python, това би било ограничено от GIL.
    /// В ЖАР, всяка нишка изпълнява код независимо.
    pub fn execute_parallel<F, T>(&self, tasks: Vec<F>) -> Vec<T>
    where
        F: FnOnce() -> T + Send + 'static,
        T: Send + 'static,
    {
        let mut handles = Vec::new();

        for task in tasks {
            let handle = thread::spawn(move || task());
            handles.push(handle);
        }

        handles
            .into_iter()
            .map(|handle| handle.join().unwrap())
            .collect()
    }

    /// Изпълнява CPU-intensive задачи паралелно
    ///
    /// Пример: Изчисляване на сума на квадратите в паралел
    pub fn parallel_sum_of_squares(&self, n: u64, chunks: usize) -> u64 {
        if chunks == 0 {
            return 0;
        }
        
        let chunks_u64 = chunks as u64;
        let chunk_size = n / chunks_u64;
        let remainder = n % chunks_u64;
        let mut tasks = Vec::new();

        for i in 0..chunks {
            let i_u64 = i as u64;
            let start = i_u64 * chunk_size + 1;
            let end = if i == chunks - 1 {
                // Последният chunk включва остатъка
                start + chunk_size - 1 + remainder
            } else {
                start + chunk_size - 1
            };

            tasks.push(move || {
                let mut sum = 0u64;
                for j in start..=end {
                    sum = sum.saturating_add(j.saturating_mul(j));
                }
                sum
            });
        }

        let results = self.execute_parallel(tasks);
        results.iter().fold(0u64, |acc, &x| acc.saturating_add(x))
    }
}

/// Демонстрация на thread-safe споделяне на данни
///
/// Rust гарантира безопасност на compile-time, без нужда от GIL.
pub struct SharedData<T> {
    data: Arc<Mutex<T>>,
}

impl<T> SharedData<T> {
    pub fn new(data: T) -> Self {
        Self {
            data: Arc::new(Mutex::new(data)),
        }
    }

    /// Безопасно споделяне между нишки
    pub fn clone_arc(&self) -> Arc<Mutex<T>> {
        Arc::clone(&self.data)
    }

    /// Безопасна операция от нишка
    pub fn modify<F>(&self, f: F)
    where
        F: FnOnce(&mut T),
    {
        let mut data = self.data.lock().unwrap();
        f(&mut *data);
    }
}

/// Бенчмарк за сравнение на паралелизъм
///
/// Демонстрира предимствата на ЖАР спрямо Python GIL.
pub fn benchmark_parallelism() {
    let executor = ParallelExecutor::new(4);
    let n = 1_000_000; // Намалено за да избегнем overflow

    // Последователно изпълнение
    let start = std::time::Instant::now();
    let mut sum = 0u64;
    for i in 1u64..=n {
        sum = sum.saturating_add(i.saturating_mul(i));
    }
    let sequential_time = start.elapsed();

    // Паралелно изпълнение (4 нишки)
    let start = std::time::Instant::now();
    let parallel_sum = executor.parallel_sum_of_squares(n, 4);
    let parallel_time = start.elapsed();

    println!("Последователно: {:?}, резултат: {}", sequential_time, sum);
    println!("Паралелно (4 нишки): {:?}, резултат: {}", parallel_time, parallel_sum);
    if parallel_time.as_secs_f64() > 0.0 {
        println!("Ускорение: {:.2}x", sequential_time.as_secs_f64() / parallel_time.as_secs_f64());
    }
    assert_eq!(sum, parallel_sum);
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_parallel_executor() {
        let executor = ParallelExecutor::new(4);
        let tasks = vec![
            || 1 + 1,
            || 2 + 2,
            || 3 + 3,
            || 4 + 4,
        ];
        let results = executor.execute_parallel(tasks);
        assert_eq!(results, vec![2, 4, 6, 8]);
    }

    #[test]
    fn test_parallel_sum_of_squares() {
        let executor = ParallelExecutor::new(4);
        let result = executor.parallel_sum_of_squares(100, 4);
        // Сума на квадратите от 1 до 100
        let expected = (1..=100).map(|i| i * i).sum::<u64>();
        assert_eq!(result, expected);
    }

    #[test]
    fn test_shared_data() {
        let shared = SharedData::new(0u64);
        let shared_clone = shared.clone_arc();

        let handle = thread::spawn(move || {
            let mut data = shared_clone.lock().unwrap();
            *data += 10;
        });

        shared.modify(|data| *data += 5);
        handle.join().unwrap();

        let result = shared.data.lock().unwrap();
        assert_eq!(*result, 15);
    }
}

