//! Repro tests with fixed seed
//!
//! These tests use fixed seeds for deterministic testing.

use zhar_core::debugging::repro_tests::{FixedSeedTest, ReproTest};

#[tokio::test]
async fn test_repro_with_fixed_seed() {
    let test = FixedSeedTest::new(42);
    let seed = test.seed();
    
    // Set seed for deterministic testing
    println!("Running repro test with seed {}", seed);
    
    // Test should be deterministic
    let r1 = test.random();
    let r2 = test.random();
    assert_eq!(r1, r2);
}

#[tokio::test]
async fn test_repro_test_struct() {
    let test = ReproTest::new("test".to_string(), 42);
    assert_eq!(test.seed(), 42);
    assert_eq!(test.name(), "test");
}

#[cfg(feature = "loom-test")]
#[test]
fn test_loom_repro_race_condition() {
    use loom::sync::{Arc, Mutex};
    use loom::thread;
    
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

