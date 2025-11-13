//! Weekly profile generator
//!
//! This binary generates weekly profiles for regression detection.

#[cfg(feature = "profiling")]
use zhar_core::profiling::weekly_profiles::WeeklyProfileManager;

#[cfg(all(feature = "profiling", any(debug_assertions, feature = "debugging")))]
use zhar_core::debugging::init_error_reporting;

#[cfg(all(feature = "profiling", feature = "pprof"))]
use pprof::ProfilerGuard;

use std::path::PathBuf;

#[cfg(feature = "profiling")]
#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    // Initialize error reporting if debugging is available
    #[cfg(any(debug_assertions, feature = "debugging"))]
    {
        init_error_reporting();
    }

    // Start pprof profiling if pprof feature is enabled
    #[cfg(feature = "pprof")]
    let _guard = ProfilerGuard::new(100).map_err(|e| format!("Failed to start profiler: {}", e))?;

    let profile_dir = std::env::var("PROFILE_DIR")
        .map(PathBuf::from)
        .unwrap_or_else(|_| PathBuf::from("profiles"));

    let mut manager = WeeklyProfileManager::new(profile_dir.clone());

    println!("Generating weekly profile...");
    let profile = manager.generate_profile().await?;

    println!("Saving profile to {:?}...", profile_dir);
    manager.save_profile(&profile).await?;

    println!("Weekly profile generated successfully!");
    println!("Timestamp: {:?}", profile.timestamp);
    println!("Metrics: {:?}", profile.metrics);
    println!("Hot paths: {:?}", profile.hot_paths);

    // Check for regressions if we have previous profiles
    if manager.profiles().len() > 1 {
        let baseline = &manager.profiles()[manager.profiles().len() - 2];
        let current = &manager.profiles()[manager.profiles().len() - 1];
        let regressions = manager.compare_profiles(baseline, current);

        if !regressions.is_empty() {
            eprintln!("\n⚠️  Performance regressions detected:");
            for regression in &regressions {
                eprintln!(
                    "  {}: {:.2}% regression ({} -> {})",
                    regression.metric,
                    regression.regression_percent,
                    regression.baseline_value,
                    regression.current_value
                );
            }
            std::process::exit(1);
        } else {
            println!("\n✅ No performance regressions detected");
        }
    }

    // Generate flamegraph if pprof is enabled
    #[cfg(feature = "pprof")]
    {
        if let Ok(report) = _guard.report().build() {
            use std::fs::File;
            let flamegraph_path = profile_dir.join("flamegraph.svg");
            let file = File::create(&flamegraph_path)
                .map_err(|e| format!("Failed to create flamegraph file: {}", e))?;
            report.flamegraph(file)
                .map_err(|e| format!("Failed to generate flamegraph: {}", e))?;
            println!("Flamegraph saved to: {:?}", flamegraph_path);
        }
    }

    Ok(())
}

#[cfg(not(feature = "profiling"))]
fn main() {
    eprintln!(
        "profile_weekly е изключен. Пусни с: \
         cargo run -p zhar_core --bin profile_weekly --features profiling"
    );
    std::process::exit(1);
}

