//! Memory Manager - Централизирано управление на паметта между всички ядра
//! 
//! Този модул осигурява безопасно споделяне на памет между Rust, C++, Go и Python ядрата,
//! като гарантира memory safety и предотвратява data races.

use std::collections::HashMap;
use std::sync::Arc;
use parking_lot::{Mutex, RwLock};
use std::alloc::{alloc, dealloc, Layout};
use std::ptr::NonNull;
use serde::{Serialize, Deserialize};

/// Типове данни за споделена памет
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub enum SharedDataType {
    Integer,
    Float,
    String,
    Array,
    Matrix,
    Custom(String),
}

/// Метаданни за споделена памет
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SharedMemoryRegion {
    pub id: String,
    pub size_bytes: usize,
    pub data_type: SharedDataType,
    pub owner_core: String,
    pub readers: Vec<String>,
    pub is_locked: bool,
    pub created_at: std::time::SystemTime,
    pub last_accessed: std::time::SystemTime,
}

/// Memory region с unsafe pointer
struct MemoryRegion {
    metadata: SharedMemoryRegion,
    ptr: NonNull<u8>,
    layout: Layout,
}

unsafe impl Send for MemoryRegion {}
unsafe impl Sync for MemoryRegion {}

impl Drop for MemoryRegion {
    fn drop(&mut self) {
        unsafe {
            dealloc(self.ptr.as_ptr(), self.layout);
        }
        println!("🧹 Memory region '{}' освободена", self.metadata.id);
    }
}

/// Централизиран memory manager
pub struct SharedMemoryManager {
    regions: Arc<RwLock<HashMap<String, Arc<Mutex<MemoryRegion>>>>>,
    allocation_stats: Arc<Mutex<AllocationStats>>,
    gc_enabled: bool,
}

#[derive(Debug, Default)]
struct AllocationStats {
    total_allocated_bytes: usize,
    total_deallocated_bytes: usize,
    active_regions: usize,
    failed_allocations: usize,
    gc_collections: usize,
}

impl SharedMemoryManager {
    pub fn new() -> Self {
        Self {
            regions: Arc::new(RwLock::new(HashMap::new())),
            allocation_stats: Arc::new(Mutex::new(AllocationStats::default())),
            gc_enabled: true,
        }
    }
    
    /// Създава нов споделен memory region
    pub fn allocate_shared_region(
        &self, 
        id: &str, 
        size_bytes: usize, 
        data_type: SharedDataType,
        owner_core: &str
    ) -> Result<String, String> {
        
        if size_bytes == 0 {
            return Err("Размерът не може да бъде нула".to_string());
        }
        
        if size_bytes > 1024 * 1024 * 1024 { // 1GB лимит
            return Err("Размерът надвишава лимита от 1GB".to_string());
        }
        
        // Проверяваме дали ID-то вече съществува
        {
            let regions = self.regions.read().unwrap();
            if regions.contains_key(id) {
                return Err(format!("Memory region '{}' вече съществува", id));
            }
        }
        
        // Създаваме layout за allocation
        let align = std::mem::align_of::<u64>(); // 8-byte alignment
        let layout = match Layout::from_size_align(size_bytes, align) {
            Ok(l) => l,
            Err(_) => return Err("Невалиден memory layout".to_string()),
        };
        
        // Allocate памет
        let ptr = unsafe {
            let raw_ptr = alloc(layout);
            if raw_ptr.is_null() {
                self.allocation_stats.lock().unwrap().failed_allocations += 1;
                return Err("Memory allocation неуспешна".to_string());
            }
            // Инициализираме с нули
            std::ptr::write_bytes(raw_ptr, 0, size_bytes);
            NonNull::new_unchecked(raw_ptr)
        };
        
        // Създаваме метаданни
        let metadata = SharedMemoryRegion {
            id: id.to_string(),
            size_bytes,
            data_type,
            owner_core: owner_core.to_string(),
            readers: Vec::new(),
            is_locked: false,
            created_at: std::time::SystemTime::now(),
            last_accessed: std::time::SystemTime::now(),
        };
        
        let region = MemoryRegion {
            metadata,
            ptr,
            layout,
        };
        
        // Добавяме към глобалния registry
        {
            let mut regions = self.regions.write().unwrap();
            regions.insert(id.to_string(), Arc::new(Mutex::new(region)));
        }
        
        // Актуализираме статистиките
        {
            let mut stats = self.allocation_stats.lock().unwrap();
            stats.total_allocated_bytes += size_bytes;
            stats.active_regions += 1;
        }
        
        println!("✅ Memory region '{}' създаден: {} bytes за {}", id, size_bytes, owner_core);
        Ok(id.to_string())
    }
    
    /// Получава достъп до memory region за четене
    pub fn read_region(&self, id: &str, reader_core: &str) -> Result<Vec<u8>, String> {
        let regions = self.regions.read().unwrap();
        
        if let Some(region_arc) = regions.get(id) {
            let mut region = region_arc.lock().unwrap();
            
            if region.metadata.is_locked {
                return Err(format!("Memory region '{}' е заключен", id));
            }
            
            // Добавяме reader ако не е добавен
            if !region.metadata.readers.contains(&reader_core.to_string()) {
                region.metadata.readers.push(reader_core.to_string());
            }
            
            region.metadata.last_accessed = std::time::SystemTime::now();
            
            // Копираме данните безопасно
            let data = unsafe {
                std::slice::from_raw_parts(region.ptr.as_ptr(), region.metadata.size_bytes).to_vec()
            };
            
            println!("📖 Core '{}' чете от region '{}'", reader_core, id);
            Ok(data)
        } else {
            Err(format!("Memory region '{}' не съществува", id))
        }
    }
    
    /// Записва данни в memory region
    pub fn write_region(&self, id: &str, data: &[u8], writer_core: &str) -> Result<(), String> {
        let regions = self.regions.read().unwrap();
        
        if let Some(region_arc) = regions.get(id) {
            let mut region = region_arc.lock().unwrap();
            
            // Проверяваме разрешения
            if region.metadata.owner_core != writer_core {
                return Err(format!("Core '{}' няма write права за region '{}'", writer_core, id));
            }
            
            if region.metadata.is_locked {
                return Err(format!("Memory region '{}' е заключен", id));
            }
            
            if data.len() > region.metadata.size_bytes {
                return Err(format!("Данните ({} bytes) надвишават размера на region-a ({} bytes)", 
                    data.len(), region.metadata.size_bytes));
            }
            
            // Записваме данните
            unsafe {
                std::ptr::copy_nonoverlapping(
                    data.as_ptr(),
                    region.ptr.as_ptr(),
                    data.len()
                );
                
                // Допълваме с нули ако е необходимо
                if data.len() < region.metadata.size_bytes {
                    std::ptr::write_bytes(
                        region.ptr.as_ptr().add(data.len()),
                        0,
                        region.metadata.size_bytes - data.len()
                    );
                }
            }
            
            region.metadata.last_accessed = std::time::SystemTime::now();
            
            println!("✏️ Core '{}' записа {} bytes в region '{}'", writer_core, data.len(), id);
            Ok(())
        } else {
            Err(format!("Memory region '{}' не съществува", id))
        }
    }
    
    /// Заключва memory region за ексклузивен достъп
    pub fn lock_region(&self, id: &str, core: &str) -> Result<(), String> {
        let regions = self.regions.read().unwrap();
        
        if let Some(region_arc) = regions.get(id) {
            let mut region = region_arc.lock().unwrap();
            
            if region.metadata.owner_core != core {
                return Err(format!("Core '{}' няма права да заключи region '{}'", core, id));
            }
            
            if region.metadata.is_locked {
                return Err(format!("Memory region '{}' вече е заключен", id));
            }
            
            region.metadata.is_locked = true;
            println!("🔒 Region '{}' заключен от {}", id, core);
            Ok(())
        } else {
            Err(format!("Memory region '{}' не съществува", id))
        }
    }
    
    /// Отключва memory region
    pub fn unlock_region(&self, id: &str, core: &str) -> Result<(), String> {
        let regions = self.regions.read().unwrap();
        
        if let Some(region_arc) = regions.get(id) {
            let mut region = region_arc.lock().unwrap();
            
            if region.metadata.owner_core != core {
                return Err(format!("Core '{}' няма права да отключи region '{}'", core, id));
            }
            
            region.metadata.is_locked = false;
            println!("🔓 Region '{}' отключен от {}", id, core);
            Ok(())
        } else {
            Err(format!("Memory region '{}' не съществува", id))
        }
    }
    
    /// Освобождава memory region
    pub fn deallocate_region(&self, id: &str, core: &str) -> Result<(), String> {
        // Проверяваме ownership
        {
            let regions = self.regions.read().unwrap();
            if let Some(region_arc) = regions.get(id) {
                let region = region_arc.lock().unwrap();
                if region.metadata.owner_core != core {
                    return Err(format!("Core '{}' няма права да освободи region '{}'", core, id));
                }
            } else {
                return Err(format!("Memory region '{}' не съществува", id));
            }
        }
        
        // Премахваме от registry (Drop trait автоматично ще освободи паметта)
        let mut regions = self.regions.write().unwrap();
        if let Some(region_arc) = regions.remove(id) {
            let region = region_arc.lock().unwrap();
            let size = region.metadata.size_bytes;
            
            // Актуализираме статистиките
            {
                let mut stats = self.allocation_stats.lock().unwrap();
                stats.total_deallocated_bytes += size;
                stats.active_regions = stats.active_regions.saturating_sub(1);
            }
            
            println!("🗑️ Memory region '{}' освободен от {} ({} bytes)", id, core, size);
            Ok(())
        } else {
            Err(format!("Memory region '{}' не може да бъде премахнат", id))
        }
    }
    
    /// Получава списък с всички memory regions
    pub fn list_regions(&self) -> Vec<SharedMemoryRegion> {
        let regions = self.regions.read().unwrap();
        let mut result = Vec::new();
        
        for region_arc in regions.values() {
            let region = region_arc.lock().unwrap();
            result.push(region.metadata.clone());
        }
        
        result
    }
    
    /// Получава статистики за memory allocation
    pub fn get_allocation_stats(&self) -> HashMap<String, f64> {
        let stats = self.allocation_stats.lock().unwrap();
        let mut result = HashMap::new();
        
        result.insert("total_allocated_mb".to_string(), stats.total_allocated_bytes as f64 / (1024.0 * 1024.0));
        result.insert("total_deallocated_mb".to_string(), stats.total_deallocated_bytes as f64 / (1024.0 * 1024.0));
        result.insert("active_regions".to_string(), stats.active_regions as f64);
        result.insert("failed_allocations".to_string(), stats.failed_allocations as f64);
        result.insert("gc_collections".to_string(), stats.gc_collections as f64);
        
        let current_usage = stats.total_allocated_bytes.saturating_sub(stats.total_deallocated_bytes);
        result.insert("current_usage_mb".to_string(), current_usage as f64 / (1024.0 * 1024.0));
        
        result
    }
    
    /// Извършва garbage collection на неизползвани regions
    pub fn garbage_collect(&self) -> usize {
        if !self.gc_enabled {
            return 0;
        }
        
        let now = std::time::SystemTime::now();
        let mut collected = 0;
        let gc_threshold = std::time::Duration::from_secs(300); // 5 минути
        
        let mut regions_to_remove = Vec::new();
        
        {
            let regions = self.regions.read().unwrap();
            for (id, region_arc) in regions.iter() {
                let region = region_arc.lock().unwrap();
                
                // Премахваме regions които не са използвани дълго време
                if let Ok(elapsed) = now.duration_since(region.metadata.last_accessed) {
                    if elapsed > gc_threshold && !region.metadata.is_locked && region.metadata.readers.is_empty() {
                        regions_to_remove.push(id.clone());
                    }
                }
            }
        }
        
        // Премахваме неизползваните regions
        {
            let mut regions = self.regions.write().unwrap();
            for id in regions_to_remove {
                if regions.remove(&id).is_some() {
                    collected += 1;
                    println!("🧹 GC освободи неизползван region '{}'", id);
                }
            }
        }
        
        // Актуализираме статистиките
        {
            let mut stats = self.allocation_stats.lock().unwrap();
            stats.gc_collections += 1;
            stats.active_regions = stats.active_regions.saturating_sub(collected);
        }
        
        if collected > 0 {
            println!("🧹 GC освободи {} неизползвани regions", collected);
        }
        
        collected
    }
}

impl Default for SharedMemoryManager {
    fn default() -> Self {
        Self::new()
    }
}

/// Глобален memory manager
lazy_static::lazy_static! {
    static ref GLOBAL_MEMORY_MANAGER: SharedMemoryManager = SharedMemoryManager::new();
}

/// Публични функции за използване от другите модули
pub fn manage_shared_memory(data: &str) -> String {
    // Парсираме заявката (JSON-подобен формат)
    if data.contains("allocate") {
        let size = 1024; // Примерен размер
        match GLOBAL_MEMORY_MANAGER.allocate_shared_region(
            "test_region", 
            size, 
            SharedDataType::Array, 
            "rust"
        ) {
            Ok(id) => format!("Създаден memory region: {}", id),
            Err(e) => format!("Грешка при allocation: {}", e),
        }
    } else if data.contains("stats") {
        let stats = GLOBAL_MEMORY_MANAGER.get_allocation_stats();
        format!("Memory статистики: {:?}", stats)
    } else if data.contains("gc") {
        let collected = GLOBAL_MEMORY_MANAGER.garbage_collect();
        format!("GC освободи {} regions", collected)
    } else {
        format!("Memory manager обработи: {}", data)
    }
}

/// Получава глобален memory manager
pub fn get_global_memory_manager() -> &'static SharedMemoryManager {
    &GLOBAL_MEMORY_MANAGER
}

#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    fn test_memory_allocation() {
        let manager = SharedMemoryManager::new();
        let result = manager.allocate_shared_region("test", 1024, SharedDataType::Array, "test_core");
        assert!(result.is_ok());
    }
    
    #[test]
    fn test_duplicate_allocation() {
        let manager = SharedMemoryManager::new();
        let _ = manager.allocate_shared_region("test", 1024, SharedDataType::Array, "test_core");
        let result = manager.allocate_shared_region("test", 1024, SharedDataType::Array, "test_core");
        assert!(result.is_err());
    }
    
    #[test]
    fn test_read_write() {
        let manager = SharedMemoryManager::new();
        let _ = manager.allocate_shared_region("rw_test", 100, SharedDataType::Array, "test_core");
        
        let test_data = vec![1, 2, 3, 4, 5];
        let write_result = manager.write_region("rw_test", &test_data, "test_core");
        assert!(write_result.is_ok());
        
        let read_result = manager.read_region("rw_test", "reader_core");
        assert!(read_result.is_ok());
        assert_eq!(read_result.unwrap()[0..5], test_data);
    }
}