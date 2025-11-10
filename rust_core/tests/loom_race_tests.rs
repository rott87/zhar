//! Loom tests for async race conditions
//!
//! These tests use loom to exhaustively test async race conditions.

#[cfg(feature = "loom-test")]
use loom::sync::{Arc, Mutex};
#[cfg(feature = "loom-test")]
use loom::thread;

#[cfg(feature = "loom-test")]
#[test]
fn test_async_race_condition() {
    loom::model(|| {
        let data = Arc::new(Mutex::new(0));
        let data_clone = Arc::clone(&data);
        
        let t1 = thread::spawn(move || {
            let mut guard = data_clone.lock().unwrap();
            *guard += 1;
        });
        
        let t2 = thread::spawn(move || {
            let mut guard = data.lock().unwrap();
            *guard += 1;
        });
        
        t1.join().unwrap();
        t2.join().unwrap();
        
        let final_value = data.lock().unwrap();
        assert_eq!(*final_value, 2);
    });
}

#[cfg(feature = "loom-test")]
#[test]
fn test_async_channel_race() {
    use loom::sync::mpsc;
    
    loom::model(|| {
        let (tx, rx) = mpsc::channel();
        let tx_clone = tx.clone();
        
        let t1 = thread::spawn(move || {
            tx.send(1).unwrap();
        });
        
        let t2 = thread::spawn(move || {
            tx_clone.send(2).unwrap();
        });
        
        t1.join().unwrap();
        t2.join().unwrap();
        
        let mut received = Vec::new();
        received.push(rx.recv().unwrap());
        received.push(rx.recv().unwrap());
        
        // Should receive both messages
        assert_eq!(received.len(), 2);
    });
}

