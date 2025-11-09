use pyo3::prelude::*;
use crate::types::ZharValue;
use bumpalo::Bump;
use std::collections::HashMap;

/// Memory pool за ефективно управление на паметта
#[pyclass]
pub struct MemoryPool {
    // Bumpalo allocator за временни обекти
    temp_arena: Bump,
    
    // String interning за често използвани стрингове
    string_cache: HashMap<String, String>,
    
    // Object pooling за често създавани обекти
    value_pool: Vec<ZharValue>,
    
    // Statistics
    allocations: usize,
    deallocations: usize,
    peak_memory: usize,
    current_memory: usize,
}

#[pymethods]
impl MemoryPool {
    #[new]
    pub fn new() -> Self {
        Self {
            temp_arena: Bump::new(),
            string_cache: HashMap::new(),
            value_pool: Vec::with_capacity(1000),
            allocations: 0,
            deallocations: 0,
            peak_memory: 0,
            current_memory: 0,
        }
    }
    
    /// Изчиства временната arena
    pub fn clear_temp(&mut self) {
        self.temp_arena.reset();
    }
    
    /// Intern string (кешира често използвани стрингове)
    pub fn intern_string(&mut self, s: String) -> String {
        if let Some(cached) = self.string_cache.get(&s) {
            cached.clone()
        } else {
            self.string_cache.insert(s.clone(), s.clone());
            s
        }
    }
    
    /// Статистики на паметта
    pub fn stats(&self) -> HashMap<String, usize> {
        let mut stats = HashMap::new();
        stats.insert("allocations".to_string(), self.allocations);
        stats.insert("deallocations".to_string(), self.deallocations);
        stats.insert("peak_memory".to_string(), self.peak_memory);
        stats.insert("current_memory".to_string(), self.current_memory);
        stats.insert("string_cache_size".to_string(), self.string_cache.len());
        stats.insert("value_pool_size".to_string(), self.value_pool.capacity());
        stats
    }
    
    /// Принудително garbage collection
    pub fn force_gc(&mut self) {
        self.clear_temp();
        
        // Освобождава неизползвани strings
        self.string_cache.shrink_to_fit();
        
        // Reset value pool
        self.value_pool.clear();
        self.value_pool.shrink_to_fit();
        self.value_pool.reserve(100);  // Keep some capacity
        
        // Update stats
        self.deallocations += 1;
        self.current_memory = self.estimate_memory_usage();
    }
    
    /// Приблизителна употреба на памет
    pub fn memory_usage(&self) -> usize {
        self.estimate_memory_usage()
    }
}

impl MemoryPool {
    /// Създава нова ZharValue (с pooling)
    pub fn create_value(&mut self, value: ZharValue) -> ZharValue {
        self.allocations += 1;
        
        // За сега просто връщаме стойността
        // В бъдеще можем да добавим истински pooling
        let size = self.estimate_value_size(&value);
        self.current_memory += size;
        if self.current_memory > self.peak_memory {
            self.peak_memory = self.current_memory;
        }
        
        value
    }
    
    /// Освобождава ZharValue
    pub fn release_value(&mut self, _value: ZharValue) {
        self.deallocations += 1;
        // Pooling logic би било тук
    }
    
    /// Приблизителен размер на стойност
    fn estimate_value_size(&self, value: &ZharValue) -> usize {
        match value {
            ZharValue::Null => 1,
            ZharValue::Bool(_) => 1,
            ZharValue::Int(_) => 8,
            ZharValue::Float(_) => 8,
            ZharValue::String(s) => s.len() + 24, // String overhead
            ZharValue::List(items) => {
                24 + items.iter().map(|v| self.estimate_value_size(v)).sum::<usize>()
            },
            ZharValue::Dict(dict) => {
                24 + dict.iter().map(|(k, v)| {
                    k.len() + self.estimate_value_size(v)
                }).sum::<usize>()
            },
            ZharValue::Function(_) => 256, // Приблизително
        }
    }
    
    /// Приблизителна употреба на памет
    fn estimate_memory_usage(&self) -> usize {
        let string_cache_size: usize = self.string_cache
            .iter()
            .map(|(k, v)| k.len() + v.len())
            .sum();
        
        string_cache_size + 
        self.value_pool.capacity() * std::mem::size_of::<ZharValue>()
    }
}

impl Default for MemoryPool {
    fn default() -> Self {
        Self::new()
    }
}

/// Smart pointer за автоматично управление на памет
pub struct ZharRef<T> {
    value: Box<T>,
    pool: *mut MemoryPool,
}

impl<T> ZharRef<T> {
    pub fn new(value: T, pool: &mut MemoryPool) -> Self {
        Self {
            value: Box::new(value),
            pool: pool as *mut MemoryPool,
        }
    }
}

impl<T> std::ops::Deref for ZharRef<T> {
    type Target = T;
    
    fn deref(&self) -> &Self::Target {
        &self.value
    }
}

impl<T> std::ops::DerefMut for ZharRef<T> {
    fn deref_mut(&mut self) -> &mut Self::Target {
        &mut self.value
    }
}

impl<T> Drop for ZharRef<T> {
    fn drop(&mut self) {
        // В production версия тук би имало cleanup логика
        unsafe {
            if !self.pool.is_null() {
                (*self.pool).deallocations += 1;
            }
        }
    }
}

/// RAII wrapper за временни обекти
pub struct TempValue<'arena> {
    _phantom: std::marker::PhantomData<&'arena ()>,
}

impl<'arena> TempValue<'arena> {
    pub fn new<T>(_arena: &'arena Bump, _value: T) -> Self {
        Self {
            _phantom: std::marker::PhantomData,
        }
    }
}