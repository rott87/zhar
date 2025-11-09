/// Garbage Collector за ЖАР VM - интеграция с Python GC
use crate::types::ZharValue;
use crate::memory::{ZharObject, ObjectPool};
use std::collections::{HashMap, HashSet};
use std::sync::{Arc, Mutex, Weak};
use std::time::Instant;

/// Типове на GC стратегии
#[derive(Debug, Clone, PartialEq)]
pub enum GCStrategy {
    MarkAndSweep,
    Generational,
    Incremental,
    Concurrent,
}

/// GC статистики
#[derive(Debug, Clone)]
pub struct GCStats {
    pub collections_count: usize,
    pub total_time: std::time::Duration,
    pub objects_collected: usize,
    pub memory_freed: usize,
    pub peak_memory: usize,
    pub current_memory: usize,
}

impl GCStats {
    pub fn new() -> Self {
        Self {
            collections_count: 0,
            total_time: std::time::Duration::new(0, 0),
            objects_collected: 0,
            memory_freed: 0,
            peak_memory: 0,
            current_memory: 0,
        }
    }
    
    pub fn record_collection(&mut self, duration: std::time::Duration, 
                           objects: usize, memory: usize) {
        self.collections_count += 1;
        self.total_time += duration;
        self.objects_collected += objects;
        self.memory_freed += memory;
    }
    
    pub fn update_memory(&mut self, current: usize) {
        self.current_memory = current;
        if current > self.peak_memory {
            self.peak_memory = current;
        }
    }
    
    pub fn average_collection_time(&self) -> std::time::Duration {
        if self.collections_count > 0 {
            self.total_time / self.collections_count as u32
        } else {
            std::time::Duration::new(0, 0)
        }
    }
}

/// GC root - корени за GC traversal
#[derive(Debug)]
pub struct GCRoot {
    pub id: usize,
    pub value: ZharValue,
    pub mark: bool,
}

/// Garbage Collector
pub struct GarbageCollector {
    strategy: GCStrategy,
    stats: GCStats,
    roots: Vec<GCRoot>,
    objects: HashMap<usize, Arc<ZharObject>>,
    weak_refs: HashMap<usize, Weak<ZharObject>>,
    object_pool: ObjectPool,
    threshold: usize,
    next_id: usize,
    enabled: bool,
}

impl GarbageCollector {
    pub fn new(strategy: GCStrategy) -> Self {
        Self {
            strategy,
            stats: GCStats::new(),
            roots: Vec::new(),
            objects: HashMap::new(),
            weak_refs: HashMap::new(),
            object_pool: ObjectPool::new(),
            threshold: 1000, // GC се изпълнява на всеки 1000 обекта
            next_id: 1,
            enabled: true,
        }
    }
    
    /// Регистрира root обект
    pub fn add_root(&mut self, value: ZharValue) -> usize {
        let id = self.next_id;
        self.next_id += 1;
        
        self.roots.push(GCRoot {
            id,
            value,
            mark: false,
        });
        
        id
    }
    
    /// Премахва root обект
    pub fn remove_root(&mut self, id: usize) {
        self.roots.retain(|root| root.id != id);
    }
    
    /// Регистрира обект за GC
    pub fn register_object(&mut self, obj: ZharObject) -> usize {
        let id = self.next_id;
        self.next_id += 1;
        
        let arc_obj = Arc::new(obj);
        self.objects.insert(id, arc_obj.clone());
        self.weak_refs.insert(id, Arc::downgrade(&arc_obj));
        
        // Проверка дали е време за GC
        if self.enabled && self.objects.len() >= self.threshold {
            self.collect();
        }
        
        id
    }
    
    /// Основен GC алгоритъм
    pub fn collect(&mut self) {
        if !self.enabled {
            return;
        }
        
        let start_time = Instant::now();
        let initial_objects = self.objects.len();
        
        match self.strategy {
            GCStrategy::MarkAndSweep => self.mark_and_sweep(),
            GCStrategy::Generational => self.generational_collect(),
            GCStrategy::Incremental => self.incremental_collect(),
            GCStrategy::Concurrent => self.concurrent_collect(),
        }
        
        let duration = start_time.elapsed();
        let collected_objects = initial_objects - self.objects.len();
        
        self.stats.record_collection(duration, collected_objects, 
                                   collected_objects * std::mem::size_of::<ZharObject>());
        self.stats.update_memory(self.objects.len() * std::mem::size_of::<ZharObject>());
        
        // Почиства weak references
        self.cleanup_weak_refs();
    }
    
    /// Mark and Sweep алгоритъм
    fn mark_and_sweep(&mut self) {
        // Mark phase
        self.mark_phase();
        
        // Sweep phase
        self.sweep_phase();
    }
    
    /// Mark phase - маркира достъпни обекти
    fn mark_phase(&mut self) {
        // Маркира всички корени
        for root in &mut self.roots {
            root.mark = true;
            self.mark_object_recursive(&root.value);
        }
    }
    
    /// Recursive marking
    fn mark_object_recursive(&mut self, value: &ZharValue) {
        match value {
            ZharValue::List(items) => {
                for item in items {
                    self.mark_object_recursive(item);
                }
            },
            ZharValue::Dict(map) => {
                for (_, val) in map {
                    self.mark_object_recursive(val);
                }
            },
            ZharValue::Function { name: _, args: _, body } => {
                for stmt in body {
                    // Тук би трябвало да има marking на statements
                    // За сега пропускаме
                    drop(stmt);
                }
            },
            _ => {} // Primitive типовете не се маркират
        }
    }
    
    /// Sweep phase - премахва немаркирани обекти
    fn sweep_phase(&mut self) {
        let mut to_remove = Vec::new();
        
        // Намира обекти за премахване
        for (id, obj) in &self.objects {
            if Arc::strong_count(obj) == 1 {
                // Само GC държи reference - може да се премахне
                to_remove.push(*id);
            }
        }
        
        // Премахва обектите
        for id in to_remove {
            if let Some(obj) = self.objects.remove(&id) {
                // Връща обекта в pool-а
                if let Ok(raw_obj) = Arc::try_unwrap(obj) {
                    self.object_pool.return_object(raw_obj);
                }
            }
        }
    }
    
    /// Generational GC
    fn generational_collect(&mut self) {
        // За сега fallback към mark and sweep
        self.mark_and_sweep();
    }
    
    /// Incremental GC
    fn incremental_collect(&mut self) {
        // За сега fallback към mark and sweep
        self.mark_and_sweep();
    }
    
    /// Concurrent GC
    fn concurrent_collect(&mut self) {
        // За сега fallback към mark and sweep  
        self.mark_and_sweep();
    }
    
    /// Почиства weak references
    fn cleanup_weak_refs(&mut self) {
        self.weak_refs.retain(|_, weak_ref| weak_ref.strong_count() > 0);
    }
    
    /// Връща статистики
    pub fn stats(&self) -> &GCStats {
        &self.stats
    }
    
    /// Активира/деактивира GC
    pub fn set_enabled(&mut self, enabled: bool) {
        self.enabled = enabled;
    }
    
    /// Проверява дали е активиран
    pub fn is_enabled(&self) -> bool {
        self.enabled
    }
    
    /// Задава threshold за автоматично стартиране
    pub fn set_threshold(&mut self, threshold: usize) {
        self.threshold = threshold;
    }
    
    /// Текуща стратегия
    pub fn strategy(&self) -> &GCStrategy {
        &self.strategy
    }
    
    /// Сменя стратегията
    pub fn set_strategy(&mut self, strategy: GCStrategy) {
        self.strategy = strategy;
    }
    
    /// Форсира GC независимо от threshold
    pub fn force_collect(&mut self) {
        let old_enabled = self.enabled;
        self.enabled = true;
        self.collect();
        self.enabled = old_enabled;
    }
    
    /// Броя на живите обекти
    pub fn live_objects(&self) -> usize {
        self.objects.len()
    }
    
    /// Приблизителна употреба на памет
    pub fn memory_usage(&self) -> usize {
        self.objects.len() * std::mem::size_of::<ZharObject>()
    }
    
    /// Почиства всичко
    pub fn clear_all(&mut self) {
        self.roots.clear();
        self.objects.clear();
        self.weak_refs.clear();
        self.object_pool.clear();
        self.stats = GCStats::new();
    }
}

/// Python GC интеграция
pub struct PythonGCBridge {
    gc: Arc<Mutex<GarbageCollector>>,
}

impl PythonGCBridge {
    pub fn new(gc: Arc<Mutex<GarbageCollector>>) -> Self {
        Self { gc }
    }
    
    /// Уведомява Python GC за нови обекти
    pub fn notify_python_gc(&self) {
        // Интеграция с Python's gc module
        // В production версия тук ще има PyO3 код
    }
    
    /// Синхронизира с Python GC cycles
    pub fn sync_with_python(&self) {
        if let Ok(mut gc) = self.gc.lock() {
            // Проверява дали Python GC е активиран cycle
            // и синхронизира нашия GC
            gc.force_collect();
        }
    }
}

impl Default for GarbageCollector {
    fn default() -> Self {
        Self::new(GCStrategy::MarkAndSweep)
    }
}

impl Default for GCStats {
    fn default() -> Self {
        Self::new()
    }
}