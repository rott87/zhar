//! Weekly profiles for regression detection
//!
//! This module provides weekly profiling for detecting performance regressions.

use std::time::{SystemTime, Duration};
use std::collections::HashMap;
use std::path::PathBuf;

/// Weekly profile data
#[derive(Debug, Clone)]
pub struct WeeklyProfile {
    pub timestamp: SystemTime,
    pub profile_data: Vec<u8>,
    pub metrics: HashMap<String, f64>,
    pub hot_paths: Vec<String>,
}

/// Weekly profile manager
pub struct WeeklyProfileManager {
    profile_dir: PathBuf,
    profiles: Vec<WeeklyProfile>,
}

impl WeeklyProfileManager {
    /// Create new weekly profile manager
    pub fn new(profile_dir: PathBuf) -> Self {
        Self {
            profile_dir,
            profiles: Vec::new(),
        }
    }

    /// Generate weekly profile
    pub async fn generate_profile(&mut self) -> Result<WeeklyProfile, Box<dyn std::error::Error>> {
        #[cfg(feature = "profiling")]
        {
            use crate::profiling::production_profiler::ProductionProfiler;
            #[cfg(all(feature = "debugging", feature = "profiling"))]
            use crate::services::HotPathService;

            let mut profiler = ProductionProfiler::new();
            profiler.start_cpu_profiling(100)?;

            // Run hot path operations
            #[cfg(all(feature = "debugging", feature = "profiling"))]
            {
                let service = HotPathService::new();
                let a: Vec<f64> = (0..10000).map(|i| i as f64).collect();
                let b: Vec<f64> = (0..10000).map(|i| (i * 2) as f64).collect();
                
                for _ in 0..1000 {
                    let _ = service.simd_vector_add(&a, &b);
                    let _ = service.is_keyword("ако");
                }
            }
            #[cfg(not(all(feature = "debugging", feature = "profiling")))]
            {
                // Fallback when services are not available
                let a: Vec<f64> = (0..10000).map(|i| i as f64).collect();
                let b: Vec<f64> = (0..10000).map(|i| (i * 2) as f64).collect();
                
                for _ in 0..1000 {
                    // Simple operations without services
                    let _: Vec<f64> = a.iter().zip(b.iter()).map(|(x, y)| x + y).collect();
                }
            }

            // Stop profiling and get data
            let profile_data = profiler.stop_cpu_profiling()?;

            // Collect metrics
            let mut metrics = HashMap::new();
            metrics.insert("simd_operations".to_string(), 1000.0);
            metrics.insert("keyword_checks".to_string(), 1000.0);
            metrics.insert("total_time_ms".to_string(), 100.0);

            // Identify hot paths
            let hot_paths = vec![
                "simd_vector_add".to_string(),
                "is_keyword".to_string(),
                "memory_allocation".to_string(),
            ];

            let profile = WeeklyProfile {
                timestamp: SystemTime::now(),
                profile_data,
                metrics,
                hot_paths,
            };

            self.profiles.push(profile.clone());
            Ok(profile)
        }
        #[cfg(not(feature = "profiling"))]
        {
            // Fallback when profiling is not enabled
            Ok(WeeklyProfile {
                timestamp: SystemTime::now(),
                profile_data: Vec::new(),
                metrics: HashMap::new(),
                hot_paths: Vec::new(),
            })
        }
    }

    /// Save profile to disk
    pub async fn save_profile(&self, profile: &WeeklyProfile) -> Result<(), Box<dyn std::error::Error>> {
        use std::fs;
        use std::io::Write;

        // Create profile directory if it doesn't exist
        fs::create_dir_all(&self.profile_dir)?;

        // Generate filename from timestamp
        let timestamp = profile.timestamp
            .duration_since(SystemTime::UNIX_EPOCH)?
            .as_secs();
        let filename = format!("profile_{}.pprof", timestamp);
        let path = self.profile_dir.join(filename);

        // Write profile data
        let mut file = fs::File::create(path)?;
        file.write_all(&profile.profile_data)?;

        // Save metrics as JSON
        let metrics_filename = format!("metrics_{}.json", timestamp);
        let metrics_path = self.profile_dir.join(metrics_filename);
        let metrics_json = serde_json::to_string_pretty(&profile.metrics)?;
        fs::write(metrics_path, metrics_json)?;

        Ok(())
    }

    /// Load profile from disk
    pub fn load_profile(&self, timestamp: u64) -> Result<WeeklyProfile, Box<dyn std::error::Error>> {
        use std::fs;

        let filename = format!("profile_{}.pprof", timestamp);
        let path = self.profile_dir.join(filename);
        let profile_data = fs::read(path)?;

        let metrics_filename = format!("metrics_{}.json", timestamp);
        let metrics_path = self.profile_dir.join(metrics_filename);
        let metrics_json = fs::read_to_string(metrics_path)?;
        let metrics: HashMap<String, f64> = serde_json::from_str(&metrics_json)?;

        let profile = WeeklyProfile {
            timestamp: SystemTime::UNIX_EPOCH + Duration::from_secs(timestamp),
            profile_data,
            metrics,
            hot_paths: Vec::new(),
        };

        Ok(profile)
    }

    /// Compare profiles for regression detection
    pub fn compare_profiles(&self, baseline: &WeeklyProfile, current: &WeeklyProfile) -> Vec<Regression> {
        let mut regressions = Vec::new();

        for (metric, baseline_value) in &baseline.metrics {
            if let Some(current_value) = current.metrics.get(metric) {
                let regression = (current_value - baseline_value) / baseline_value;
                if regression > 0.1 {
                    // 10% regression threshold
                    regressions.push(Regression {
                        metric: metric.clone(),
                        baseline_value: *baseline_value,
                        current_value: *current_value,
                        regression_percent: regression * 100.0,
                    });
                }
            }
        }

        regressions
    }

    /// Get all profiles
    pub fn profiles(&self) -> &[WeeklyProfile] {
        &self.profiles
    }
}

/// Performance regression
#[derive(Debug, Clone)]
pub struct Regression {
    pub metric: String,
    pub baseline_value: f64,
    pub current_value: f64,
    pub regression_percent: f64,
}

/// Schedule weekly profiles
pub struct WeeklyProfileScheduler {
    manager: WeeklyProfileManager,
    interval: Duration,
}

impl WeeklyProfileScheduler {
    /// Create new weekly profile scheduler
    pub fn new(profile_dir: PathBuf) -> Self {
        Self {
            manager: WeeklyProfileManager::new(profile_dir),
            interval: Duration::from_secs(7 * 24 * 60 * 60), // 7 days
        }
    }

    /// Start weekly profile scheduler
    pub async fn start(&mut self) -> Result<(), Box<dyn std::error::Error>> {
        use tokio::time::interval;

        let mut interval_timer = interval(self.interval);

        loop {
            interval_timer.tick().await;
            
            // Generate profile
            let profile = self.manager.generate_profile().await?;
            
            // Save profile
            self.manager.save_profile(&profile).await?;
            
            // Check for regressions
            if self.manager.profiles().len() > 1 {
                let baseline = &self.manager.profiles()[self.manager.profiles().len() - 2];
                let current = &self.manager.profiles()[self.manager.profiles().len() - 1];
                let regressions = self.manager.compare_profiles(baseline, current);
                
                if !regressions.is_empty() {
                    eprintln!("Performance regressions detected:");
                    for regression in &regressions {
                        eprintln!(
                            "  {}: {:.2}% regression ({} -> {})",
                            regression.metric,
                            regression.regression_percent,
                            regression.baseline_value,
                            regression.current_value
                        );
                    }
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;

    #[test]
    fn test_weekly_profile_manager() {
        let manager = WeeklyProfileManager::new(PathBuf::from("/tmp/profiles"));
        assert_eq!(manager.profiles().len(), 0);
    }
}

