//! Publishing backend for Rust grammar modules.
//!
//! Provides functionality to publish Rust grammar modules as:
//! - Python extensions (via PyO3/maturin)
//! - C libraries (via cbindgen)
//! - Standalone binaries

use std::path::{Path, PathBuf};
use std::process::Command;

/// Publishing backend configuration
#[derive(Debug, Clone)]
pub struct PublishConfig {
    /// Output directory
    pub output_dir: PathBuf,
    
    /// Target formats
    pub formats: Vec<PublishFormat>,
    
    /// Build features
    pub features: Vec<String>,
    
    /// Release mode
    pub release: bool,
}

/// Publishing formats
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PublishFormat {
    /// Python extension (wheel)
    Python,
    
    /// C library (static/dynamic)
    CLibrary,
    
    /// Standalone binary
    Binary,
}

impl PublishConfig {
    /// Create new publish config
    pub fn new(output_dir: impl AsRef<Path>) -> Self {
        Self {
            output_dir: output_dir.as_ref().to_path_buf(),
            formats: vec![PublishFormat::Python],
            features: vec!["python-bindings".to_string()],
            release: true,
        }
    }
    
    /// Add format
    pub fn with_format(mut self, format: PublishFormat) -> Self {
        self.formats.push(format);
        self
    }
    
    /// Add feature
    pub fn with_feature(mut self, feature: impl Into<String>) -> Self {
        self.features.push(feature.into());
        self
    }
    
    /// Set release mode
    pub fn with_release(mut self, release: bool) -> Self {
        self.release = release;
        self
    }
}

/// Publishing backend
pub struct PublishBackend {
    config: PublishConfig,
}

impl PublishBackend {
    /// Create new publishing backend
    pub fn new(config: PublishConfig) -> Self {
        Self { config }
    }
    
    /// Publish module
    pub fn publish(&self) -> Result<Vec<PathBuf>, String> {
        let mut outputs = Vec::new();
        
        for format in &self.config.formats {
            match format {
                PublishFormat::Python => {
                    let output = self.publish_python()?;
                    outputs.push(output);
                }
                PublishFormat::CLibrary => {
                    let output = self.publish_c_library()?;
                    outputs.push(output);
                }
                PublishFormat::Binary => {
                    let output = self.publish_binary()?;
                    outputs.push(output);
                }
            }
        }
        
        Ok(outputs)
    }
    
    /// Publish as Python extension
    fn publish_python(&self) -> Result<PathBuf, String> {
        // Build with maturin
        let mut cmd = Command::new("maturin");
        cmd.arg("build")
            .arg("--release")
            .arg("--out")
            .arg(&self.config.output_dir);
        
        // Add features
        if !self.config.features.is_empty() {
            cmd.arg("--features").arg(self.config.features.join(","));
        }
        
        let output = cmd.output().map_err(|e| format!("Failed to run maturin: {}", e))?;
        
        if !output.status.success() {
            return Err(format!(
                "Maturin build failed: {}",
                String::from_utf8_lossy(&output.stderr)
            ));
        }
        
        // Find generated wheel
        let _wheel_pattern = format!("{}/*.whl", self.config.output_dir.display());
        let wheels: Vec<PathBuf> = std::fs::read_dir(&self.config.output_dir)
            .map_err(|e| format!("Failed to read output directory: {}", e))?
            .filter_map(|entry| {
                let entry = entry.ok()?;
                let path = entry.path();
                if path.extension() == Some(std::ffi::OsStr::new("whl")) {
                    Some(path)
                } else {
                    None
                }
            })
            .collect();
        
        if wheels.is_empty() {
            return Err("No wheel file generated".to_string());
        }
        
        Ok(wheels[0].clone())
    }
    
    /// Publish as C library
    fn publish_c_library(&self) -> Result<PathBuf, String> {
        // Build with cargo
        let mut cmd = Command::new("cargo");
        cmd.arg("build")
            .arg("--lib")
            .arg("--target")
            .arg("x86_64-unknown-linux-gnu");
        
        if self.config.release {
            cmd.arg("--release");
        }
        
        // Add features
        if !self.config.features.is_empty() {
            cmd.arg("--features").arg(self.config.features.join(","));
        }
        
        let output = cmd.output().map_err(|e| format!("Failed to run cargo: {}", e))?;
        
        if !output.status.success() {
            return Err(format!(
                "Cargo build failed: {}",
                String::from_utf8_lossy(&output.stderr)
            ));
        }
        
        // Generate C headers with cbindgen
        let mut cbindgen_cmd = Command::new("cbindgen");
        cbindgen_cmd
            .arg("--config")
            .arg("cbindgen.toml")
            .arg("--crate")
            .arg("zhar_core")
            .arg("--output")
            .arg(self.config.output_dir.join("zhar_core.h"));
        
        let cbindgen_output = cbindgen_cmd
            .output()
            .map_err(|e| format!("Failed to run cbindgen: {}", e))?;
        
        if !cbindgen_output.status.success() {
            return Err(format!(
                "Cbindgen failed: {}",
                String::from_utf8_lossy(&cbindgen_output.stderr)
            ));
        }
        
        // Find generated library
        let lib_path = if self.config.release {
            "target/x86_64-unknown-linux-gnu/release/libzhar_core.a"
        } else {
            "target/x86_64-unknown-linux-gnu/debug/libzhar_core.a"
        };
        
        Ok(PathBuf::from(lib_path))
    }
    
    /// Publish as standalone binary
    fn publish_binary(&self) -> Result<PathBuf, String> {
        // Build with cargo
        let mut cmd = Command::new("cargo");
        cmd.arg("build")
            .arg("--bin")
            .arg("zhar_core")
            .arg("--target")
            .arg("x86_64-unknown-linux-gnu");
        
        if self.config.release {
            cmd.arg("--release");
        }
        
        // Add features
        if !self.config.features.is_empty() {
            cmd.arg("--features").arg(self.config.features.join(","));
        }
        
        let output = cmd.output().map_err(|e| format!("Failed to run cargo: {}", e))?;
        
        if !output.status.success() {
            return Err(format!(
                "Cargo build failed: {}",
                String::from_utf8_lossy(&output.stderr)
            ));
        }
        
        // Find generated binary
        let bin_path = if self.config.release {
            "target/x86_64-unknown-linux-gnu/release/zhar_core"
        } else {
            "target/x86_64-unknown-linux-gnu/debug/zhar_core"
        };
        
        Ok(PathBuf::from(bin_path))
    }
}

