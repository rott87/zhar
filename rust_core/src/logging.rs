//! Professional Logging System for ЖАР Rust Core
//!
//! Provides structured logging with different log levels, filtering,
//! and optional integration with Python logging.

use once_cell::sync::Lazy;
use std::sync::{Arc, Mutex};
use std::time::{SystemTime, UNIX_EPOCH};

/// Log levels following standard conventions
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum LogLevel {
    /// Trace level - very detailed debugging
    Trace = 0,
    /// Debug level - debugging information
    Debug = 1,
    /// Info level - general information
    Info = 2,
    /// Warn level - warnings
    Warn = 3,
    /// Error level - errors
    Error = 4,
    /// Critical level - critical errors
    Critical = 5,
}

impl LogLevel {
    /// Get log level name
    pub fn name(&self) -> &'static str {
        match self {
            LogLevel::Trace => "TRACE",
            LogLevel::Debug => "DEBUG",
            LogLevel::Info => "INFO",
            LogLevel::Warn => "WARN",
            LogLevel::Error => "ERROR",
            LogLevel::Critical => "CRITICAL",
        }
    }

    /// Parse log level from string
    #[allow(clippy::should_implement_trait)]
    pub fn from_str(s: &str) -> Option<Self> {
        match s.to_uppercase().as_str() {
            "TRACE" => Some(LogLevel::Trace),
            "DEBUG" => Some(LogLevel::Debug),
            "INFO" => Some(LogLevel::Info),
            "WARN" | "WARNING" => Some(LogLevel::Warn),
            "ERROR" => Some(LogLevel::Error),
            "CRITICAL" | "CRIT" => Some(LogLevel::Critical),
            _ => None,
        }
    }
}

/// Log entry structure
#[derive(Debug, Clone)]
pub struct LogEntry {
    pub timestamp: u64,
    pub level: LogLevel,
    pub component: String,
    pub message: String,
    pub context: Option<String>,
}

impl LogEntry {
    /// Create a new log entry
    pub fn new(level: LogLevel, component: &str, message: &str) -> Self {
        let timestamp = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_secs();
        Self {
            timestamp,
            level,
            component: component.to_string(),
            message: message.to_string(),
            context: None,
        }
    }

    /// Add context to log entry
    pub fn with_context(mut self, context: &str) -> Self {
        self.context = Some(context.to_string());
        self
    }

    /// Format log entry as string
    pub fn format(&self) -> String {
        let timestamp_str = format!("{}", self.timestamp);
        let level_str = self.level.name();
        let context_str = self
            .context
            .as_ref()
            .map(|c| format!(" [{}]", c))
            .unwrap_or_default();
        format!(
            "[{}] {} [{}] {}{}",
            timestamp_str, level_str, self.component, self.message, context_str
        )
    }
}

/// Logger configuration
#[derive(Debug, Clone)]
pub struct LoggerConfig {
    pub min_level: LogLevel,
    pub enable_timestamps: bool,
    pub enable_colors: bool,
    pub component_filter: Option<String>,
}

impl Default for LoggerConfig {
    fn default() -> Self {
        Self {
            // Default to Warn level to reduce noise
            min_level: LogLevel::Warn,
            enable_timestamps: true,
            enable_colors: false,
            component_filter: None,
        }
    }
}

/// Main logger struct
pub struct Logger {
    config: Arc<Mutex<LoggerConfig>>,
    entries: Arc<Mutex<Vec<LogEntry>>>,
    max_entries: usize,
}

impl Logger {
    /// Create a new logger with default configuration
    pub fn new() -> Self {
        Self::with_config(LoggerConfig::default())
    }

    /// Create a new logger with custom configuration
    pub fn with_config(config: LoggerConfig) -> Self {
        Self {
            config: Arc::new(Mutex::new(config)),
            entries: Arc::new(Mutex::new(Vec::new())),
            max_entries: 1000,
        }
    }

    /// Create a new logger with a specific log level
    pub fn with_level(level: LogLevel) -> Self {
        let mut config = LoggerConfig::default();
        config.min_level = level;
        Self::with_config(config)
    }

    /// Set minimum log level
    pub fn set_min_level(&self, level: LogLevel) {
        if let Ok(mut config) = self.config.lock() {
            config.min_level = level;
        }
    }

    /// Set log level (alias for set_min_level)
    pub fn set_level(&self, level: LogLevel) {
        self.set_min_level(level);
    }

    /// Get current minimum log level
    pub fn level(&self) -> LogLevel {
        if let Ok(config) = self.config.lock() {
            config.min_level
        } else {
            LogLevel::Warn // Default
        }
    }

    /// Log a message
    pub fn log(&self, entry: LogEntry) {
        // Check if we should log this entry
        let should_log = {
            if let Ok(config) = self.config.lock() {
                entry.level >= config.min_level
                    && config
                        .component_filter
                        .as_ref()
                        .map(|f| entry.component.contains(f))
                        .unwrap_or(true)
            } else {
                false
            }
        };

        if should_log {
            // Print to stdout/stderr
            match entry.level {
                LogLevel::Error | LogLevel::Critical => {
                    eprintln!("{}", entry.format());
                }
                _ => {
                    println!("{}", entry.format());
                }
            }

            // Store entry
            if let Ok(mut entries) = self.entries.lock() {
                entries.push(entry);
                // Keep only last max_entries
                if entries.len() > self.max_entries {
                    entries.remove(0);
                }
            }
        }
    }

    /// Log at trace level
    pub fn trace(&self, component: &str, message: &str) {
        self.log(LogEntry::new(LogLevel::Trace, component, message));
    }

    /// Log at debug level
    pub fn debug(&self, component: &str, message: &str) {
        self.log(LogEntry::new(LogLevel::Debug, component, message));
    }

    /// Log at info level
    pub fn info(&self, component: &str, message: &str) {
        self.log(LogEntry::new(LogLevel::Info, component, message));
    }

    /// Log at warn level
    pub fn warn(&self, component: &str, message: &str) {
        self.log(LogEntry::new(LogLevel::Warn, component, message));
    }

    /// Log at error level
    pub fn error(&self, component: &str, message: &str) {
        self.log(LogEntry::new(LogLevel::Error, component, message));
    }

    /// Log at critical level
    pub fn critical(&self, component: &str, message: &str) {
        self.log(LogEntry::new(LogLevel::Critical, component, message));
    }

    /// Get recent log entries
    pub fn get_entries(&self, count: usize) -> Vec<LogEntry> {
        if let Ok(entries) = self.entries.lock() {
            let start = entries.len().saturating_sub(count);
            entries[start..].to_vec()
        } else {
            Vec::new()
        }
    }

    /// Clear all log entries
    pub fn clear(&self) {
        if let Ok(mut entries) = self.entries.lock() {
            entries.clear();
        }
    }
}

impl Default for Logger {
    fn default() -> Self {
        Self::new()
    }
}

// Global logger instance
pub static GLOBAL_LOGGER: Lazy<Logger> = Lazy::new(|| Logger::new());

/// Convenience macros for logging
#[macro_export]
macro_rules! log_trace {
    ($component:expr, $($arg:tt)*) => {
        $crate::logging::GLOBAL_LOGGER.trace($component, &format!($($arg)*));
    };
}

#[macro_export]
macro_rules! log_debug {
    ($component:expr, $($arg:tt)*) => {
        $crate::logging::GLOBAL_LOGGER.debug($component, &format!($($arg)*));
    };
}

#[macro_export]
macro_rules! log_info {
    ($component:expr, $($arg:tt)*) => {
        $crate::logging::GLOBAL_LOGGER.info($component, &format!($($arg)*));
    };
}

#[macro_export]
macro_rules! log_warn {
    ($component:expr, $($arg:tt)*) => {
        $crate::logging::GLOBAL_LOGGER.warn($component, &format!($($arg)*));
    };
}

#[macro_export]
macro_rules! log_error {
    ($component:expr, $($arg:tt)*) => {
        $crate::logging::GLOBAL_LOGGER.error($component, &format!($($arg)*));
    };
}

#[macro_export]
macro_rules! log_critical {
    ($component:expr, $($arg:tt)*) => {
        $crate::logging::GLOBAL_LOGGER.critical($component, &format!($($arg)*));
    };
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_log_level_parsing() {
        assert_eq!(LogLevel::from_str("TRACE"), Some(LogLevel::Trace));
        assert_eq!(LogLevel::from_str("DEBUG"), Some(LogLevel::Debug));
        assert_eq!(LogLevel::from_str("INFO"), Some(LogLevel::Info));
        assert_eq!(LogLevel::from_str("WARN"), Some(LogLevel::Warn));
        assert_eq!(LogLevel::from_str("ERROR"), Some(LogLevel::Error));
        assert_eq!(LogLevel::from_str("CRITICAL"), Some(LogLevel::Critical));
        assert_eq!(LogLevel::from_str("INVALID"), None);
    }

    #[test]
    fn test_logging() {
        let logger = Logger::new();
        
        // Test different log levels
        logger.trace("test", "Trace message");
        logger.debug("test", "Debug message");
        logger.info("test", "Info message");
        logger.warn("test", "Warn message");
        logger.error("test", "Error message");
        logger.critical("test", "Critical message");
        
        // Test log level filtering
        logger.set_min_level(LogLevel::Warn);
        logger.info("test", "This should not appear");
        logger.warn("test", "This should appear");
        
        // Test getting entries
        let entries = logger.get_entries(10);
        assert!(!entries.is_empty());
    }
}

/// Python bindings for logging
use pyo3::prelude::*;

#[pyclass]
pub struct PyLogger {
    logger: Arc<Logger>,
}

#[pymethods]
impl PyLogger {
    #[new]
    #[pyo3(signature = (level=None))]
    fn new(level: Option<String>) -> PyResult<Self> {
        let logger = if let Some(level_str) = level {
            let log_level = LogLevel::from_str(&level_str)
                .ok_or_else(|| pyo3::exceptions::PyValueError::new_err(
                    format!("Invalid log level: {}", level_str)
                ))?;
            let logger = Logger::new();
            logger.set_min_level(log_level);
            Arc::new(logger)
        } else {
            Arc::new(Logger::new())
        };
        Ok(Self { logger })
    }

    fn trace(&self, component: &str, message: &str) {
        self.logger.trace(component, message);
    }

    fn debug(&self, component: &str, message: &str) {
        self.logger.debug(component, message);
    }

    fn info(&self, component: &str, message: &str) {
        self.logger.info(component, message);
    }

    fn warn(&self, component: &str, message: &str) {
        self.logger.warn(component, message);
    }

    fn error(&self, component: &str, message: &str) {
        self.logger.error(component, message);
    }

    fn critical(&self, component: &str, message: &str) {
        self.logger.critical(component, message);
    }

    fn get_recent_logs(&self, count: usize) -> Vec<String> {
        self.logger
            .get_entries(count)
            .iter()
            .map(|e| e.format())
            .collect()
    }
}

