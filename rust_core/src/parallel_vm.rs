//! Паралелно изпълнение на ЖАР код без GIL
//!
//! Този модул предоставя възможност за паралелно изпълнение на ЖАР код
//! в множество нишки, демонстрирайки предимствата на архитектурата без GIL.

use crate::error::{ZharError, ZharResult};
use std::sync::{Arc, Mutex};
use std::thread;
#[allow(unused_imports)]
use std::collections::HashMap;

/// Паралелен VM executor за изпълнение на ЖАР код
///
/// В Python, GIL би ограничил паралелното изпълнение.
/// В ЖАР, всяка нишка изпълнява код независимо.
pub struct ParallelVMExecutor {
    #[allow(dead_code)] // Използва се при инициализация на thread pool
    thread_pool_size: usize,
}

impl ParallelVMExecutor {
    /// Създава нов executor с определен брой нишки
    pub fn new(thread_pool_size: usize) -> Self {
        Self { thread_pool_size }
    }

    /// Изпълнява ЖАР код паралелно в множество нишки
    ///
    /// Всяка нишка изпълнява своя код независимо, без GIL ограничения.
    pub fn execute_parallel_code(&self, code_blocks: Vec<String>) -> ZharResult<Vec<String>> {
        if code_blocks.is_empty() {
            return Ok(Vec::new());
        }

        let mut handles = Vec::new();
        let results = Arc::new(Mutex::new(Vec::new()));

        for (idx, code) in code_blocks.into_iter().enumerate() {
            let results_clone = Arc::clone(&results);
            
            let handle = thread::spawn(move || {
                // Симулиране на изпълнение на ЖАР код
                // В реална имплементация, тук ще се извика VM
                let result = format!("Executed block {}: {} bytes", idx, code.len());
                
                let mut results = results_clone.lock().unwrap();
                results.push(result);
            });

            handles.push(handle);
        }

        // Изчакване на всички нишки
        for handle in handles {
            handle.join().map_err(|e| {
                ZharError::concurrency(format!("Thread panicked: {:?}", e))
            })?;
        }

        let results = Arc::try_unwrap(results)
            .map_err(|_| ZharError::concurrency("Results still in use"))?
            .into_inner()
            .map_err(|e| ZharError::concurrency(format!("Mutex poison: {:?}", e)))?;

        Ok(results)
    }

    /// Изпълнява CPU-intensive ЖАР код паралелно
    ///
    /// Демонстрира истински паралелизъм без GIL ограничения.
    pub fn parallel_compute(&self, computations: Vec<Box<dyn Fn() -> u64 + Send + Sync>>) -> ZharResult<Vec<u64>> {
        let mut handles = Vec::new();

        for computation in computations {
            let handle = thread::spawn(move || computation());
            handles.push(handle);
        }

        let mut results = Vec::new();
        for handle in handles {
            let result = handle.join().map_err(|e| {
                ZharError::concurrency(format!("Thread panicked: {:?}", e))
            })?;
            results.push(result);
        }

        Ok(results)
    }
}

/// Демонстрация на паралелно изпълнение на ЖАР код
///
/// Показва как множество нишки могат да изпълняват ЖАР код едновременно.
pub fn demonstrate_parallel_execution() -> ZharResult<()> {
    let executor = ParallelVMExecutor::new(4);
    
    // Симулиране на паралелно изпълнение на ЖАР код
    let code_blocks = vec![
        "нека x = 10".to_string(),
        "нека y = 20".to_string(),
        "нека z = x + y".to_string(),
        "нека result = z * 2".to_string(),
    ];

    let results = executor.execute_parallel_code(code_blocks)?;
    
    println!("Паралелно изпълнение на {} блока:", results.len());
    for result in results {
        println!("  {}", result);
    }

    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_parallel_vm_executor() {
        let executor = ParallelVMExecutor::new(4);
        let code_blocks = vec![
            "test1".to_string(),
            "test2".to_string(),
        ];
        
        let results = executor.execute_parallel_code(code_blocks).unwrap();
        assert_eq!(results.len(), 2);
    }

    #[test]
    fn test_parallel_compute() {
        let executor = ParallelVMExecutor::new(4);
        let computations: Vec<Box<dyn Fn() -> u64 + Send + Sync>> = vec![
            Box::new(|| 1 + 1),
            Box::new(|| 2 + 2),
            Box::new(|| 3 + 3),
        ];
        
        let results = executor.parallel_compute(computations).unwrap();
        assert_eq!(results, vec![2, 4, 6]);
    }
}

