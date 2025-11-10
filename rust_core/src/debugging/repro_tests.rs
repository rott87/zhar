//! Repro tests with fixed seed
//!
//! This module provides repro tests with fixed seed for deterministic testing.

use std::collections::hash_map::DefaultHasher;
use std::hash::{Hash, Hasher};

/// Repro test with fixed seed
pub struct ReproTest {
    seed: u64,
    name: String,
}

impl ReproTest {
    /// Create new repro test with fixed seed
    pub fn new(name: String, seed: u64) -> Self {
        Self { seed, name }
    }

    /// Get seed
    pub fn seed(&self) -> u64 {
        self.seed
    }

    /// Get name
    pub fn name(&self) -> &str {
        &self.name
    }
}

/// Fixed seed test helper
pub struct FixedSeedTest {
    seed: u64,
}

impl FixedSeedTest {
    /// Create new fixed seed test
    pub fn new(seed: u64) -> Self {
        Self { seed }
    }

    /// Get seed
    pub fn seed(&self) -> u64 {
        self.seed
    }

    /// Generate deterministic random value
    pub fn random(&self) -> u64 {
        let mut hasher = DefaultHasher::new();
        self.seed.hash(&mut hasher);
        hasher.finish()
    }
}

/// Helper for creating repro test
#[macro_export]
macro_rules! repro_test {
    (
        $(#[$meta:meta])*
        $name:ident, $seed:expr
    ) => {
        $(#[$meta])*
        #[tokio::test]
        async fn $name() {
            use zhar_core::debugging::repro_tests::FixedSeedTest;
            
            let test = FixedSeedTest::new($seed);
            let seed = test.seed();
            
            // Set seed for deterministic testing
            // In practice, this would be used with a PRNG
            println!("Running repro test {} with seed {}", stringify!($name), seed);
            
            // Test body would go here
        }
    };
}

/// Helper for creating loom repro test
#[macro_export]
macro_rules! loom_repro_test {
    (
        $(#[$meta:meta])*
        $name:ident, $seed:expr
    ) => {
        $(#[$meta])*
        #[cfg(feature = "loom-test")]
        #[test]
        fn $name() {
            use zhar_core::debugging::repro_tests::FixedSeedTest;
            
            let test = FixedSeedTest::new($seed);
            let seed = test.seed();
            
            loom::model_with_seed(seed, || {
                // Loom test body would go here
            });
        }
    };
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_repro_test() {
        let test = ReproTest::new("test".to_string(), 42);
        assert_eq!(test.seed(), 42);
        assert_eq!(test.name(), "test");
    }

    #[test]
    fn test_fixed_seed_test() {
        let test = FixedSeedTest::new(42);
        assert_eq!(test.seed(), 42);
        
        // Should be deterministic
        let r1 = test.random();
        let r2 = test.random();
        assert_eq!(r1, r2);
    }
}

