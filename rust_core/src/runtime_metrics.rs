//! Runtime Metrics за ЖАР Rust Core
//!
//! Този модул предоставя performance counters и metrics събиране
//! за мониторинг на runtime поведението.
//!
//! # Features
//!
//! - Instruction counters
//! - Memory allocation tracking
//! - GC statistics
//! - Function call profiling
//! - Unicode operation metrics
//!
//! # Example
//!
//! ```rust
//! use zhar_core::runtime_metrics::{RuntimeMetrics, MetricsCollector};
//!
//! let mut metrics = RuntimeMetrics::new();
//! metrics.record_instruction("LOAD_CONST");
//! metrics.record_allocation(1024);
//! println!("{}", metrics.summary());
//! ```

use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, AtomicUsize, Ordering};
use std::sync::{Arc, RwLock};
use std::time::{Duration, Instant};

/// Runtime Metrics Collector
#[derive(Debug)]
pub struct RuntimeMetrics {
    /// Instruction counters by opcode
    instruction_counts: Arc<RwLock<HashMap<String, u64>>>,
    
    /// Total instructions executed
    total_instructions: AtomicU64,
    
    /// Memory allocations
    allocations_count: AtomicU64,
    allocations_bytes: AtomicU64,
    deallocations_count: AtomicU64,
    deallocations_bytes: AtomicU64,
    
    /// Peak memory usage
    peak_memory_bytes: AtomicU64,
    current_memory_bytes: AtomicU64,
    
    /// GC statistics
    gc_collections: AtomicU64,
    gc_total_time_ns: AtomicU64,
    gc_objects_collected: AtomicU64,
    
    /// Function call profiling
    function_calls: Arc<RwLock<HashMap<String, FunctionMetrics>>>,
    
    /// Unicode operations
    unicode_normalizations: AtomicU64,
    unicode_validations: AtomicU64,
    confusable_checks: AtomicU64,
    
    /// Start time for uptime calculation
    start_time: Instant,
    
    /// Enabled flag
    enabled: bool,
}

/// Function-level metrics
#[derive(Debug, Clone, Default)]
pub struct FunctionMetrics {
    pub call_count: u64,
    pub total_time_ns: u64,
    pub min_time_ns: u64,
    pub max_time_ns: u64,
    pub avg_time_ns: u64,
}

/// Metrics snapshot for export
#[derive(Debug, Clone)]
pub struct MetricsSnapshot {
    pub uptime_seconds: f64,
    pub total_instructions: u64,
    pub instructions_per_second: f64,
    
    pub memory: MemoryMetrics,
    pub gc: GCMetrics,
    pub unicode: UnicodeMetrics,
    
    pub top_instructions: Vec<(String, u64)>,
    pub top_functions: Vec<(String, FunctionMetrics)>,
}

/// Memory-related metrics
#[derive(Debug, Clone, Default)]
pub struct MemoryMetrics {
    pub allocations_count: u64,
    pub allocations_bytes: u64,
    pub deallocations_count: u64,
    pub deallocations_bytes: u64,
    pub peak_bytes: u64,
    pub current_bytes: u64,
}

/// GC-related metrics
#[derive(Debug, Clone, Default)]
pub struct GCMetrics {
    pub collections: u64,
    pub total_time_ms: f64,
    pub objects_collected: u64,
    pub avg_time_ms: f64,
}

/// Unicode-related metrics
#[derive(Debug, Clone, Default)]
pub struct UnicodeMetrics {
    pub normalizations: u64,
    pub validations: u64,
    pub confusable_checks: u64,
}

impl RuntimeMetrics {
    /// Create a new metrics collector
    pub fn new() -> Self {
        Self {
            instruction_counts: Arc::new(RwLock::new(HashMap::new())),
            total_instructions: AtomicU64::new(0),
            allocations_count: AtomicU64::new(0),
            allocations_bytes: AtomicU64::new(0),
            deallocations_count: AtomicU64::new(0),
            deallocations_bytes: AtomicU64::new(0),
            peak_memory_bytes: AtomicU64::new(0),
            current_memory_bytes: AtomicU64::new(0),
            gc_collections: AtomicU64::new(0),
            gc_total_time_ns: AtomicU64::new(0),
            gc_objects_collected: AtomicU64::new(0),
            function_calls: Arc::new(RwLock::new(HashMap::new())),
            unicode_normalizations: AtomicU64::new(0),
            unicode_validations: AtomicU64::new(0),
            confusable_checks: AtomicU64::new(0),
            start_time: Instant::now(),
            enabled: true,
        }
    }
    
    /// Create a disabled metrics collector (no-op)
    pub fn disabled() -> Self {
        let mut m = Self::new();
        m.enabled = false;
        m
    }
    
    /// Check if metrics collection is enabled
    #[inline]
    pub fn is_enabled(&self) -> bool {
        self.enabled
    }
    
    /// Enable/disable metrics collection
    pub fn set_enabled(&mut self, enabled: bool) {
        self.enabled = enabled;
    }
    
    // =========================================================================
    // Instruction Tracking
    // =========================================================================
    
    /// Record an instruction execution
    #[inline]
    pub fn record_instruction(&self, opcode: &str) {
        if !self.enabled { return; }
        
        self.total_instructions.fetch_add(1, Ordering::Relaxed);
        
        if let Ok(mut counts) = self.instruction_counts.write() {
            *counts.entry(opcode.to_string()).or_insert(0) += 1;
        }
    }
    
    /// Record multiple instructions at once (batch)
    pub fn record_instructions_batch(&self, opcodes: &[&str]) {
        if !self.enabled { return; }
        
        self.total_instructions.fetch_add(opcodes.len() as u64, Ordering::Relaxed);
        
        if let Ok(mut counts) = self.instruction_counts.write() {
            for opcode in opcodes {
                *counts.entry(opcode.to_string()).or_insert(0) += 1;
            }
        }
    }
    
    // =========================================================================
    // Memory Tracking
    // =========================================================================
    
    /// Record a memory allocation
    #[inline]
    pub fn record_allocation(&self, bytes: usize) {
        if !self.enabled { return; }
        
        self.allocations_count.fetch_add(1, Ordering::Relaxed);
        self.allocations_bytes.fetch_add(bytes as u64, Ordering::Relaxed);
        
        let new_current = self.current_memory_bytes.fetch_add(bytes as u64, Ordering::Relaxed) + bytes as u64;
        
        // Update peak if necessary
        let mut peak = self.peak_memory_bytes.load(Ordering::Relaxed);
        while new_current > peak {
            match self.peak_memory_bytes.compare_exchange_weak(
                peak,
                new_current,
                Ordering::Relaxed,
                Ordering::Relaxed,
            ) {
                Ok(_) => break,
                Err(p) => peak = p,
            }
        }
    }
    
    /// Record a memory deallocation
    #[inline]
    pub fn record_deallocation(&self, bytes: usize) {
        if !self.enabled { return; }
        
        self.deallocations_count.fetch_add(1, Ordering::Relaxed);
        self.deallocations_bytes.fetch_add(bytes as u64, Ordering::Relaxed);
        self.current_memory_bytes.fetch_sub(bytes as u64, Ordering::Relaxed);
    }
    
    // =========================================================================
    // GC Tracking
    // =========================================================================
    
    /// Record a GC collection
    pub fn record_gc_collection(&self, duration: Duration, objects_collected: usize) {
        if !self.enabled { return; }
        
        self.gc_collections.fetch_add(1, Ordering::Relaxed);
        self.gc_total_time_ns.fetch_add(duration.as_nanos() as u64, Ordering::Relaxed);
        self.gc_objects_collected.fetch_add(objects_collected as u64, Ordering::Relaxed);
    }
    
    // =========================================================================
    // Function Call Tracking
    // =========================================================================
    
    /// Record a function call
    pub fn record_function_call(&self, name: &str, duration: Duration) {
        if !self.enabled { return; }
        
        let duration_ns = duration.as_nanos() as u64;
        
        if let Ok(mut calls) = self.function_calls.write() {
            let entry = calls.entry(name.to_string()).or_default();
            entry.call_count += 1;
            entry.total_time_ns += duration_ns;
            
            if entry.min_time_ns == 0 || duration_ns < entry.min_time_ns {
                entry.min_time_ns = duration_ns;
            }
            if duration_ns > entry.max_time_ns {
                entry.max_time_ns = duration_ns;
            }
            entry.avg_time_ns = entry.total_time_ns / entry.call_count;
        }
    }
    
    /// Start timing a function (returns a guard)
    pub fn start_function_timing(&self, name: &str) -> Option<FunctionTimer> {
        if !self.enabled { return None; }
        
        Some(FunctionTimer {
            metrics: self,
            name: name.to_string(),
            start: Instant::now(),
        })
    }
    
    // =========================================================================
    // Unicode Tracking
    // =========================================================================
    
    /// Record a Unicode normalization
    #[inline]
    pub fn record_unicode_normalization(&self) {
        if !self.enabled { return; }
        self.unicode_normalizations.fetch_add(1, Ordering::Relaxed);
    }
    
    /// Record a Unicode validation
    #[inline]
    pub fn record_unicode_validation(&self) {
        if !self.enabled { return; }
        self.unicode_validations.fetch_add(1, Ordering::Relaxed);
    }
    
    /// Record a confusable check
    #[inline]
    pub fn record_confusable_check(&self) {
        if !self.enabled { return; }
        self.confusable_checks.fetch_add(1, Ordering::Relaxed);
    }
    
    // =========================================================================
    // Snapshots & Reporting
    // =========================================================================
    
    /// Get a snapshot of current metrics
    pub fn snapshot(&self) -> MetricsSnapshot {
        let uptime = self.start_time.elapsed();
        let total_instructions = self.total_instructions.load(Ordering::Relaxed);
        
        // Top instructions
        let top_instructions = if let Ok(counts) = self.instruction_counts.read() {
            let mut sorted: Vec<_> = counts.iter()
                .map(|(k, v)| (k.clone(), *v))
                .collect();
            sorted.sort_by(|a, b| b.1.cmp(&a.1));
            sorted.truncate(10);
            sorted
        } else {
            vec![]
        };
        
        // Top functions
        let top_functions = if let Ok(calls) = self.function_calls.read() {
            let mut sorted: Vec<_> = calls.iter()
                .map(|(k, v)| (k.clone(), v.clone()))
                .collect();
            sorted.sort_by(|a, b| b.1.total_time_ns.cmp(&a.1.total_time_ns));
            sorted.truncate(10);
            sorted
        } else {
            vec![]
        };
        
        let gc_collections = self.gc_collections.load(Ordering::Relaxed);
        let gc_total_time_ns = self.gc_total_time_ns.load(Ordering::Relaxed);
        
        MetricsSnapshot {
            uptime_seconds: uptime.as_secs_f64(),
            total_instructions,
            instructions_per_second: if uptime.as_secs_f64() > 0.0 {
                total_instructions as f64 / uptime.as_secs_f64()
            } else {
                0.0
            },
            
            memory: MemoryMetrics {
                allocations_count: self.allocations_count.load(Ordering::Relaxed),
                allocations_bytes: self.allocations_bytes.load(Ordering::Relaxed),
                deallocations_count: self.deallocations_count.load(Ordering::Relaxed),
                deallocations_bytes: self.deallocations_bytes.load(Ordering::Relaxed),
                peak_bytes: self.peak_memory_bytes.load(Ordering::Relaxed),
                current_bytes: self.current_memory_bytes.load(Ordering::Relaxed),
            },
            
            gc: GCMetrics {
                collections: gc_collections,
                total_time_ms: gc_total_time_ns as f64 / 1_000_000.0,
                objects_collected: self.gc_objects_collected.load(Ordering::Relaxed),
                avg_time_ms: if gc_collections > 0 {
                    (gc_total_time_ns as f64 / gc_collections as f64) / 1_000_000.0
                } else {
                    0.0
                },
            },
            
            unicode: UnicodeMetrics {
                normalizations: self.unicode_normalizations.load(Ordering::Relaxed),
                validations: self.unicode_validations.load(Ordering::Relaxed),
                confusable_checks: self.confusable_checks.load(Ordering::Relaxed),
            },
            
            top_instructions,
            top_functions,
        }
    }
    
    /// Get a human-readable summary
    pub fn summary(&self) -> String {
        let snap = self.snapshot();
        
        let mut s = String::new();
        s.push_str("═══════════════════════════════════════════════════════════\n");
        s.push_str("                    ЖАР Runtime Metrics                     \n");
        s.push_str("═══════════════════════════════════════════════════════════\n\n");
        
        s.push_str(&format!("⏱️  Uptime: {:.2}s\n", snap.uptime_seconds));
        s.push_str(&format!("📊 Total Instructions: {}\n", snap.total_instructions));
        s.push_str(&format!("⚡ Instructions/sec: {:.0}\n\n", snap.instructions_per_second));
        
        s.push_str("📦 Memory:\n");
        s.push_str(&format!("   Allocations: {} ({} bytes)\n", 
            snap.memory.allocations_count, snap.memory.allocations_bytes));
        s.push_str(&format!("   Deallocations: {} ({} bytes)\n",
            snap.memory.deallocations_count, snap.memory.deallocations_bytes));
        s.push_str(&format!("   Peak: {} bytes\n", snap.memory.peak_bytes));
        s.push_str(&format!("   Current: {} bytes\n\n", snap.memory.current_bytes));
        
        s.push_str("🗑️  GC:\n");
        s.push_str(&format!("   Collections: {}\n", snap.gc.collections));
        s.push_str(&format!("   Total time: {:.2}ms\n", snap.gc.total_time_ms));
        s.push_str(&format!("   Objects collected: {}\n", snap.gc.objects_collected));
        s.push_str(&format!("   Avg time: {:.2}ms\n\n", snap.gc.avg_time_ms));
        
        s.push_str("🔤 Unicode:\n");
        s.push_str(&format!("   Normalizations: {}\n", snap.unicode.normalizations));
        s.push_str(&format!("   Validations: {}\n", snap.unicode.validations));
        s.push_str(&format!("   Confusable checks: {}\n\n", snap.unicode.confusable_checks));
        
        if !snap.top_instructions.is_empty() {
            s.push_str("📈 Top Instructions:\n");
            for (opcode, count) in &snap.top_instructions {
                s.push_str(&format!("   {}: {}\n", opcode, count));
            }
            s.push('\n');
        }
        
        if !snap.top_functions.is_empty() {
            s.push_str("⏳ Hottest Functions:\n");
            for (name, metrics) in &snap.top_functions {
                s.push_str(&format!("   {}: {} calls, {:.2}ms total\n",
                    name, metrics.call_count, metrics.total_time_ns as f64 / 1_000_000.0));
            }
        }
        
        s.push_str("\n═══════════════════════════════════════════════════════════\n");
        s
    }
    
    /// Reset all metrics
    pub fn reset(&self) {
        self.total_instructions.store(0, Ordering::Relaxed);
        self.allocations_count.store(0, Ordering::Relaxed);
        self.allocations_bytes.store(0, Ordering::Relaxed);
        self.deallocations_count.store(0, Ordering::Relaxed);
        self.deallocations_bytes.store(0, Ordering::Relaxed);
        self.peak_memory_bytes.store(0, Ordering::Relaxed);
        self.current_memory_bytes.store(0, Ordering::Relaxed);
        self.gc_collections.store(0, Ordering::Relaxed);
        self.gc_total_time_ns.store(0, Ordering::Relaxed);
        self.gc_objects_collected.store(0, Ordering::Relaxed);
        self.unicode_normalizations.store(0, Ordering::Relaxed);
        self.unicode_validations.store(0, Ordering::Relaxed);
        self.confusable_checks.store(0, Ordering::Relaxed);
        
        if let Ok(mut counts) = self.instruction_counts.write() {
            counts.clear();
        }
        if let Ok(mut calls) = self.function_calls.write() {
            calls.clear();
        }
    }
}

impl Default for RuntimeMetrics {
    fn default() -> Self {
        Self::new()
    }
}

/// RAII guard for function timing
pub struct FunctionTimer<'a> {
    metrics: &'a RuntimeMetrics,
    name: String,
    start: Instant,
}

impl<'a> Drop for FunctionTimer<'a> {
    fn drop(&mut self) {
        let duration = self.start.elapsed();
        self.metrics.record_function_call(&self.name, duration);
    }
}

// =============================================================================
// Global Metrics Instance
// =============================================================================

lazy_static::lazy_static! {
    /// Global runtime metrics instance
    pub static ref GLOBAL_METRICS: RuntimeMetrics = RuntimeMetrics::new();
}

/// Convenience macro for recording instructions
#[macro_export]
macro_rules! record_instruction {
    ($opcode:expr) => {
        $crate::runtime_metrics::GLOBAL_METRICS.record_instruction($opcode);
    };
}

/// Convenience macro for timing functions
#[macro_export]
macro_rules! time_function {
    ($name:expr) => {
        $crate::runtime_metrics::GLOBAL_METRICS.start_function_timing($name)
    };
}

// =============================================================================
// Tests
// =============================================================================

#[cfg(test)]
mod tests {
    use super::*;
    use std::thread;
    
    #[test]
    fn test_instruction_recording() {
        let metrics = RuntimeMetrics::new();
        
        metrics.record_instruction("LOAD_CONST");
        metrics.record_instruction("LOAD_CONST");
        metrics.record_instruction("ADD");
        
        let snap = metrics.snapshot();
        assert_eq!(snap.total_instructions, 3);
    }
    
    #[test]
    fn test_memory_tracking() {
        let metrics = RuntimeMetrics::new();
        
        metrics.record_allocation(1024);
        metrics.record_allocation(2048);
        metrics.record_deallocation(1024);
        
        let snap = metrics.snapshot();
        assert_eq!(snap.memory.allocations_count, 2);
        assert_eq!(snap.memory.allocations_bytes, 3072);
        assert_eq!(snap.memory.deallocations_count, 1);
        assert_eq!(snap.memory.current_bytes, 2048);
        assert_eq!(snap.memory.peak_bytes, 3072);
    }
    
    #[test]
    fn test_gc_tracking() {
        let metrics = RuntimeMetrics::new();
        
        metrics.record_gc_collection(Duration::from_millis(10), 100);
        metrics.record_gc_collection(Duration::from_millis(20), 200);
        
        let snap = metrics.snapshot();
        assert_eq!(snap.gc.collections, 2);
        assert_eq!(snap.gc.objects_collected, 300);
        assert!((snap.gc.total_time_ms - 30.0).abs() < 1.0);
    }
    
    #[test]
    fn test_function_timing() {
        let metrics = RuntimeMetrics::new();
        
        {
            let _timer = metrics.start_function_timing("test_func");
            thread::sleep(Duration::from_millis(10));
        }
        
        let snap = metrics.snapshot();
        assert!(!snap.top_functions.is_empty());
        assert_eq!(snap.top_functions[0].0, "test_func");
        assert_eq!(snap.top_functions[0].1.call_count, 1);
    }
    
    #[test]
    fn test_unicode_tracking() {
        let metrics = RuntimeMetrics::new();
        
        metrics.record_unicode_normalization();
        metrics.record_unicode_normalization();
        metrics.record_unicode_validation();
        metrics.record_confusable_check();
        
        let snap = metrics.snapshot();
        assert_eq!(snap.unicode.normalizations, 2);
        assert_eq!(snap.unicode.validations, 1);
        assert_eq!(snap.unicode.confusable_checks, 1);
    }
    
    #[test]
    fn test_disabled_metrics() {
        let metrics = RuntimeMetrics::disabled();
        
        metrics.record_instruction("TEST");
        metrics.record_allocation(1024);
        
        let snap = metrics.snapshot();
        assert_eq!(snap.total_instructions, 0);
        assert_eq!(snap.memory.allocations_count, 0);
    }
    
    #[test]
    fn test_reset() {
        let metrics = RuntimeMetrics::new();
        
        metrics.record_instruction("TEST");
        metrics.record_allocation(1024);
        
        metrics.reset();
        
        let snap = metrics.snapshot();
        assert_eq!(snap.total_instructions, 0);
        assert_eq!(snap.memory.allocations_count, 0);
    }
}

