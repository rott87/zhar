/// Parallel Processing Module for ЖАР VM
/// 
/// Provides thread-safe parallel execution capabilities
use crate::types::ZharValue;
use rayon::prelude::*;
use std::sync::{Arc, Mutex};
use std::collections::HashMap;
use std::sync::atomic::{AtomicUsize, Ordering};

/// Thread-safe execution context
pub struct ParallelExecutor {
    worker_count: usize,
    task_queue: Arc<Mutex<Vec<ParallelTask>>>,
    results: Arc<Mutex<HashMap<usize, ZharValue>>>,
    next_task_id: AtomicUsize,
}

/// Task for parallel execution
#[derive(Debug, Clone)]
pub struct ParallelTask {
    pub id: usize,
    pub task_type: TaskType,
    pub data: Vec<ZharValue>,
    pub operation: String,
}

/// Types of parallel tasks
#[derive(Debug, Clone)]
pub enum TaskType {
    MapOperation,      // Apply function to each element
    ReduceOperation,   // Reduce array to single value
    FilterOperation,   // Filter elements based on predicate
    MathOperation,     // Mathematical operations
    StringOperation,   // String processing
}

/// Parallel operation results
#[derive(Debug)]
pub struct ParallelResult {
    pub task_id: usize,
    pub result: ZharValue,
    pub execution_time: std::time::Duration,
    pub worker_id: usize,
}

impl ParallelExecutor {
    pub fn new() -> Self {
        let worker_count = rayon::current_num_threads();
        
        Self {
            worker_count,
            task_queue: Arc::new(Mutex::new(Vec::new())),
            results: Arc::new(Mutex::new(HashMap::new())),
            next_task_id: AtomicUsize::new(1),
        }
    }
    
    /// Submit a parallel task
    pub fn submit_task(&self, task_type: TaskType, data: Vec<ZharValue>, operation: String) -> usize {
        let task_id = self.next_task_id.fetch_add(1, Ordering::SeqCst);
        
        let task = ParallelTask {
            id: task_id,
            task_type,
            data,
            operation,
        };
        
        if let Ok(mut queue) = self.task_queue.lock() {
            queue.push(task);
        }
        
        task_id
    }
    
    /// Execute all queued tasks in parallel
    pub fn execute_all(&self) -> Vec<ParallelResult> {
        let tasks = if let Ok(mut queue) = self.task_queue.lock() {
            std::mem::take(&mut *queue)
        } else {
            return Vec::new();
        };
        
        let results: Vec<ParallelResult> = tasks
            .into_par_iter()
            .map(|task| {
                let start_time = std::time::Instant::now();
                let result = self.execute_task(&task);
                let execution_time = start_time.elapsed();
                
                ParallelResult {
                    task_id: task.id,
                    result,
                    execution_time,
                    worker_id: rayon::current_thread_index().unwrap_or(0),
                }
            })
            .collect();
        
        // Store results
        if let Ok(mut result_map) = self.results.lock() {
            for result in &results {
                result_map.insert(result.task_id, result.result.clone());
            }
        }
        
        results
    }
    
    /// Execute a single task
    fn execute_task(&self, task: &ParallelTask) -> ZharValue {
        match &task.task_type {
            TaskType::MapOperation => self.execute_map(task),
            TaskType::ReduceOperation => self.execute_reduce(task),
            TaskType::FilterOperation => self.execute_filter(task),
            TaskType::MathOperation => self.execute_math(task),
            TaskType::StringOperation => self.execute_string(task),
        }
    }
    
    /// Execute map operation: apply function to each element
    fn execute_map(&self, task: &ParallelTask) -> ZharValue {
        let results: Vec<ZharValue> = task.data
            .par_iter()
            .map(|value| {
                match &task.operation[..] {
                    "square" => match value {
                        ZharValue::Int(i) => ZharValue::Int(i * i),
                        ZharValue::Float(f) => ZharValue::Float(f * f),
                        _ => value.clone(),
                    },
                    "double" => match value {
                        ZharValue::Int(i) => ZharValue::Int(i * 2),
                        ZharValue::Float(f) => ZharValue::Float(f * 2.0),
                        _ => value.clone(),
                    },
                    "abs" => match value {
                        ZharValue::Int(i) => ZharValue::Int(i.abs()),
                        ZharValue::Float(f) => ZharValue::Float(f.abs()),
                        _ => value.clone(),
                    },
                    "uppercase" => match value {
                        ZharValue::String(s) => ZharValue::String(s.to_uppercase()),
                        _ => value.clone(),
                    },
                    "lowercase" => match value {
                        ZharValue::String(s) => ZharValue::String(s.to_lowercase()),
                        _ => value.clone(),
                    },
                    _ => value.clone(),
                }
            })
            .collect();
        
        ZharValue::List(results)
    }
    
    /// Execute reduce operation: reduce array to single value
    fn execute_reduce(&self, task: &ParallelTask) -> ZharValue {
        match &task.operation[..] {
            "sum" => {
                let sum = task.data
                    .par_iter()
                    .map(|value| match value {
                        ZharValue::Int(i) => *i as f64,
                        ZharValue::Float(f) => *f,
                        _ => 0.0,
                    })
                    .sum::<f64>();
                
                if sum.fract() == 0.0 {
                    ZharValue::Int(sum as i64)
                } else {
                    ZharValue::Float(sum)
                }
            },
            "max" => {
                task.data
                    .par_iter()
                    .cloned()
                    .reduce(
                        || ZharValue::Int(i64::MIN),
                        |a, b| {
                            match (&a, &b) {
                                (ZharValue::Int(x), ZharValue::Int(y)) => {
                                    if x > y { a } else { b }
                                },
                                (ZharValue::Float(x), ZharValue::Float(y)) => {
                                    if x > y { a } else { b }
                                },
                                (ZharValue::Int(x), ZharValue::Float(y)) => {
                                    if (*x as f64) > *y { a } else { b }
                                },
                                (ZharValue::Float(x), ZharValue::Int(y)) => {
                                    if *x > (*y as f64) { a } else { b }
                                },
                                _ => a,
                            }
                        }
                    )
            },
            "min" => {
                task.data
                    .par_iter()
                    .cloned()
                    .reduce(
                        || ZharValue::Int(i64::MAX),
                        |a, b| {
                            match (&a, &b) {
                                (ZharValue::Int(x), ZharValue::Int(y)) => {
                                    if x < y { a } else { b }
                                },
                                (ZharValue::Float(x), ZharValue::Float(y)) => {
                                    if x < y { a } else { b }
                                },
                                (ZharValue::Int(x), ZharValue::Float(y)) => {
                                    if (*x as f64) < *y { a } else { b }
                                },
                                (ZharValue::Float(x), ZharValue::Int(y)) => {
                                    if *x < (*y as f64) { a } else { b }
                                },
                                _ => a,
                            }
                        }
                    )
            },
            "count" => ZharValue::Int(task.data.len() as i64),
            "concat" => {
                let result = task.data
                    .par_iter()
                    .map(|value| match value {
                        ZharValue::String(s) => s.clone(),
                        _ => format!("{:?}", value),
                    })
                    .reduce(String::new, |mut acc, s| {
                        acc.push_str(&s);
                        acc
                    });
                ZharValue::String(result)
            },
            _ => ZharValue::Null,
        }
    }
    
    /// Execute filter operation
    fn execute_filter(&self, task: &ParallelTask) -> ZharValue {
        let filtered: Vec<ZharValue> = task.data
            .par_iter()
            .filter(|value| {
                match &task.operation[..] {
                    "positive" => match value {
                        ZharValue::Int(i) => *i > 0,
                        ZharValue::Float(f) => *f > 0.0,
                        _ => false,
                    },
                    "negative" => match value {
                        ZharValue::Int(i) => *i < 0,
                        ZharValue::Float(f) => *f < 0.0,
                        _ => false,
                    },
                    "even" => match value {
                        ZharValue::Int(i) => i % 2 == 0,
                        _ => false,
                    },
                    "odd" => match value {
                        ZharValue::Int(i) => i % 2 != 0,
                        _ => false,
                    },
                    "non_empty" => match value {
                        ZharValue::String(s) => !s.is_empty(),
                        ZharValue::List(l) => !l.is_empty(),
                        ZharValue::Dict(d) => !d.is_empty(),
                        _ => true,
                    },
                    _ => true,
                }
            })
            .cloned()
            .collect();
        
        ZharValue::List(filtered)
    }
    
    /// Execute mathematical operation
    fn execute_math(&self, task: &ParallelTask) -> ZharValue {
        match &task.operation[..] {
            "vector_add" => {
                if task.data.len() % 2 != 0 {
                    return ZharValue::String("Error: vector_add needs even number of elements".to_string());
                }
                
                let mid = task.data.len() / 2;
                let (vec_a, vec_b) = task.data.split_at(mid);
                
                let result: Vec<ZharValue> = vec_a
                    .par_iter()
                    .zip(vec_b.par_iter())
                    .map(|(a, b)| {
                        match (a, b) {
                            (ZharValue::Int(x), ZharValue::Int(y)) => ZharValue::Int(x + y),
                            (ZharValue::Float(x), ZharValue::Float(y)) => ZharValue::Float(x + y),
                            (ZharValue::Int(x), ZharValue::Float(y)) => ZharValue::Float(*x as f64 + y),
                            (ZharValue::Float(x), ZharValue::Int(y)) => ZharValue::Float(x + *y as f64),
                            _ => ZharValue::Null,
                        }
                    })
                    .collect();
                
                ZharValue::List(result)
            },
            "dot_product" => {
                if task.data.len() % 2 != 0 {
                    return ZharValue::String("Error: dot_product needs even number of elements".to_string());
                }
                
                let mid = task.data.len() / 2;
                let (vec_a, vec_b) = task.data.split_at(mid);
                
                let dot_product: f64 = vec_a
                    .par_iter()
                    .zip(vec_b.par_iter())
                    .map(|(a, b)| {
                        match (a, b) {
                            (ZharValue::Int(x), ZharValue::Int(y)) => (*x as f64) * (*y as f64),
                            (ZharValue::Float(x), ZharValue::Float(y)) => x * y,
                            (ZharValue::Int(x), ZharValue::Float(y)) => (*x as f64) * y,
                            (ZharValue::Float(x), ZharValue::Int(y)) => x * (*y as f64),
                            _ => 0.0,
                        }
                    })
                    .sum();
                
                if dot_product.fract() == 0.0 {
                    ZharValue::Int(dot_product as i64)
                } else {
                    ZharValue::Float(dot_product)
                }
            },
            "matrix_transpose" => {
                // Assuming data is a flattened matrix with dimensions encoded somehow
                // For simplicity, assume it's a square matrix
                let size = (task.data.len() as f64).sqrt() as usize;
                if size * size != task.data.len() {
                    return ZharValue::String("Error: matrix must be square".to_string());
                }
                
                let mut transposed = vec![ZharValue::Null; task.data.len()];
                
                (0..size).into_par_iter().for_each(|i| {
                    for j in 0..size {
                        let src_idx = i * size + j;
                        let dst_idx = j * size + i;
                        transposed[dst_idx] = task.data[src_idx].clone();
                    }
                });
                
                ZharValue::List(transposed)
            },
            _ => ZharValue::Null,
        }
    }
    
    /// Execute string operation
    fn execute_string(&self, task: &ParallelTask) -> ZharValue {
        match &task.operation[..] {
            "parallel_search" => {
                if task.data.len() < 2 {
                    return ZharValue::String("Error: parallel_search needs text and pattern".to_string());
                }
                
                let text = match &task.data[0] {
                    ZharValue::String(s) => s,
                    _ => return ZharValue::String("Error: first argument must be string".to_string()),
                };
                
                let pattern = match &task.data[1] {
                    ZharValue::String(s) => s,
                    _ => return ZharValue::String("Error: second argument must be string".to_string()),
                };
                
                // Split text into chunks for parallel processing
                let chunk_size = std::cmp::max(text.len() / self.worker_count, pattern.len());
                let chunks: Vec<&str> = text.as_bytes()
                    .chunks(chunk_size)
                    .map(|chunk| std::str::from_utf8(chunk).unwrap_or(""))
                    .collect();
                
                let indices: Vec<usize> = chunks
                    .par_iter()
                    .enumerate()
                    .filter_map(|(chunk_idx, chunk)| {
                        chunk.find(pattern).map(|pos| chunk_idx * chunk_size + pos)
                    })
                    .collect();
                
                let zhar_indices: Vec<ZharValue> = indices
                    .into_iter()
                    .map(|i| ZharValue::Int(i as i64))
                    .collect();
                
                ZharValue::List(zhar_indices)
            },
            "word_count" => {
                let counts: HashMap<String, i64> = task.data
                    .par_iter()
                    .filter_map(|value| {
                        if let ZharValue::String(s) = value {
                            Some(s.split_whitespace().map(|word| word.to_lowercase()))
                        } else {
                            None
                        }
                    })
                    .flatten()
                    .fold(
                        HashMap::new,
                        |mut acc, word| {
                            *acc.entry(word).or_insert(0) += 1;
                            acc
                        }
                    )
                    .reduce(
                        HashMap::new,
                        |mut acc, map| {
                            for (word, count) in map {
                                *acc.entry(word).or_insert(0) += count;
                            }
                            acc
                        }
                    );
                
                let zhar_dict: HashMap<String, ZharValue> = counts
                    .into_iter()
                    .map(|(k, v)| (k, ZharValue::Int(v)))
                    .collect();
                
                ZharValue::Dict(zhar_dict)
            },
            _ => ZharValue::Null,
        }
    }
    
    /// Get result for a specific task
    pub fn get_result(&self, task_id: usize) -> Option<ZharValue> {
        if let Ok(results) = self.results.lock() {
            results.get(&task_id).cloned()
        } else {
            None
        }
    }
    
    /// Get executor statistics
    pub fn get_stats(&self) -> HashMap<String, usize> {
        let mut stats = HashMap::new();
        stats.insert("worker_count".to_string(), self.worker_count);
        
        if let Ok(queue) = self.task_queue.lock() {
            stats.insert("queued_tasks".to_string(), queue.len());
        }
        
        if let Ok(results) = self.results.lock() {
            stats.insert("completed_tasks".to_string(), results.len());
        }
        
        stats.insert("next_task_id".to_string(), self.next_task_id.load(Ordering::SeqCst));
        
        stats
    }
    
    /// Clear all results and queued tasks
    pub fn clear(&self) {
        if let Ok(mut queue) = self.task_queue.lock() {
            queue.clear();
        }
        if let Ok(mut results) = self.results.lock() {
            results.clear();
        }
        self.next_task_id.store(1, Ordering::SeqCst);
    }
    
    /// Check if executor is busy
    pub fn is_busy(&self) -> bool {
        if let Ok(queue) = self.task_queue.lock() {
            !queue.is_empty()
        } else {
            false
        }
    }
}

/// Helper functions for creating common parallel tasks
impl ParallelExecutor {
    /// Create a map task
    pub fn map_task(&self, data: Vec<ZharValue>, operation: &str) -> usize {
        self.submit_task(TaskType::MapOperation, data, operation.to_string())
    }
    
    /// Create a reduce task
    pub fn reduce_task(&self, data: Vec<ZharValue>, operation: &str) -> usize {
        self.submit_task(TaskType::ReduceOperation, data, operation.to_string())
    }
    
    /// Create a filter task
    pub fn filter_task(&self, data: Vec<ZharValue>, operation: &str) -> usize {
        self.submit_task(TaskType::FilterOperation, data, operation.to_string())
    }
    
    /// Create a math task
    pub fn math_task(&self, data: Vec<ZharValue>, operation: &str) -> usize {
        self.submit_task(TaskType::MathOperation, data, operation.to_string())
    }
    
    /// Create a string task
    pub fn string_task(&self, data: Vec<ZharValue>, operation: &str) -> usize {
        self.submit_task(TaskType::StringOperation, data, operation.to_string())
    }
}

impl Default for ParallelExecutor {
    fn default() -> Self {
        Self::new()
    }
}