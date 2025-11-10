//! Weekly profile generator
//!
//! This binary generates weekly profiles for regression detection.

use zhar_core::profiling::weekly_profiles::WeeklyProfileManager;
use std::path::PathBuf;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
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

    Ok(())
}

