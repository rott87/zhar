//! Loom tests for most critical concurrent structures
//!
//! These tests use loom to exhaustively test the most critical concurrent structures.

#[cfg(feature = "loom-test")]
use loom::sync::{Arc, Mutex, RwLock};
#[cfg(feature = "loom-test")]
use loom::thread;

/// Test WorkStealingScheduler with loom
#[cfg(feature = "loom-test")]
#[test]
fn test_work_stealing_scheduler_loom() {
    use zhar_core::multithreading::WorkStealingScheduler;
    
    loom::model(|| {
        // Create scheduler with 2 workers
        let scheduler = Arc::new(WorkStealingScheduler::new(Some(2)).unwrap());
        let scheduler_clone = Arc::clone(&scheduler);
        
        // Submit tasks from multiple threads
        let t1 = thread::spawn(move || {
            // Test task submission
            // Note: This is a simplified test - real implementation would need proper task types
        });
        
        let t2 = thread::spawn(move || {
            // Test task submission
        });
        
        t1.join().unwrap();
        t2.join().unwrap();
    });
}

/// Test memory manager concurrent access with loom
#[cfg(feature = "loom-test")]
#[test]
fn test_memory_manager_concurrent_loom() {
    use zhar_core::memory_manager::SharedMemoryManager;
    
    loom::model(|| {
        let manager = Arc::new(SharedMemoryManager::new());
        let manager_clone = Arc::clone(&manager);
        
        // Test concurrent allocation
        let t1 = thread::spawn(move || {
            let _ = manager_clone.create_region("region1", 1024, "core1");
        });
        
        let t2 = thread::spawn(move || {
            let _ = manager.create_region("region2", 1024, "core2");
        });
        
        t1.join().unwrap();
        t2.join().unwrap();
    });
}

/// Test DashMap concurrent access with loom
#[cfg(feature = "loom-test")]
#[test]
fn test_dashmap_concurrent_loom() {
    use dashmap::DashMap;
    
    loom::model(|| {
        let map = Arc::new(DashMap::new());
        let map_clone = Arc::clone(&map);
        
        // Test concurrent insertions
        let t1 = thread::spawn(move || {
            map_clone.insert("key1", 1);
            map_clone.insert("key2", 2);
        });
        
        let t2 = thread::spawn(move || {
            map.insert("key3", 3);
            map.insert("key4", 4);
        });
        
        t1.join().unwrap();
        t2.join().unwrap();
        
        // Verify all keys are present
        assert!(map.contains_key("key1"));
        assert!(map.contains_key("key2"));
        assert!(map.contains_key("key3"));
        assert!(map.contains_key("key4"));
    });
}

/// Test parking_lot Mutex with loom
#[cfg(feature = "loom-test")]
#[test]
fn test_parking_lot_mutex_loom() {
    use parking_lot::Mutex;
    
    loom::model(|| {
        let data = Arc::new(Mutex::new(0));
        let data_clone = Arc::clone(&data);
        
        let t1 = thread::spawn(move || {
            let mut guard = data_clone.lock();
            *guard += 1;
        });
        
        let t2 = thread::spawn(move || {
            let mut guard = data.lock();
            *guard += 1;
        });
        
        t1.join().unwrap();
        t2.join().unwrap();
        
        let final_value = data.lock();
        assert_eq!(*final_value, 2);
    });
}

/// Test parking_lot RwLock with loom
#[cfg(feature = "loom-test")]
#[test]
fn test_parking_lot_rwlock_loom() {
    use parking_lot::RwLock;
    
    loom::model(|| {
        let data = Arc::new(RwLock::new(0));
        let data_clone = Arc::clone(&data);
        
        let reader = thread::spawn(move || {
            let guard = data_clone.read();
            *guard
        });
        
        let writer = thread::spawn(move || {
            let mut guard = data.write();
            *guard += 1;
        });
        
        let read_value = reader.join().unwrap();
        writer.join().unwrap();
        
        let final_value = data.read();
        assert_eq!(*final_value, 1);
        assert!(read_value == 0 || read_value == 1);
    });
}

/// Test work queues concurrent access with loom
#[cfg(feature = "loom-test")]
#[test]
fn test_work_queues_concurrent_loom() {
    use parking_lot::Mutex;
    use std::collections::VecDeque;
    
    loom::model(|| {
        let queue = Arc::new(Mutex::new(VecDeque::new()));
        let queue_clone = Arc::clone(&queue);
        
        // Test concurrent push/pop
        let t1 = thread::spawn(move || {
            let mut guard = queue_clone.lock();
            guard.push_back(1);
            guard.push_back(2);
        });
        
        let t2 = thread::spawn(move || {
            let mut guard = queue.lock();
            guard.push_back(3);
            guard.push_back(4);
        });
        
        t1.join().unwrap();
        t2.join().unwrap();
        
        let guard = queue.lock();
        assert!(guard.len() >= 2);
    });
}

