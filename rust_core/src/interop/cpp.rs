//! C++ integration via cxx/cbindgen
//!
//! This module provides stable C ABI for C++ integration.
//! Avoid unsafe outside thin FFI layer.

use std::ffi::{CStr, CString};
use std::os::raw::{c_char, c_int, c_double};

/// Thin FFI layer for C++ integration
/// All unsafe code is isolated here
mod ffi {
    use super::*;

    // C ABI functions for C++ integration
    extern "C" {
        /// Initialize C++ core
        pub fn zhar_cpp_init(config_path: *const c_char) -> c_int;

        /// Shutdown C++ core
        pub fn zhar_cpp_shutdown() -> c_int;

        /// Execute C++ operation
        pub fn zhar_cpp_execute(
            operation: *const c_char,
            data: *const c_char,
            result: *mut c_char,
            result_size: usize,
        ) -> c_int;

        /// Matrix multiplication
        pub fn zhar_cpp_matrix_multiply(
            a: *const c_double,
            b: *const c_double,
            result: *mut c_double,
            size: c_int,
        ) -> c_int;

        /// SIMD operations
        pub fn zhar_cpp_simd_operations(
            data: *const c_double,
            result: *mut c_double,
            size: c_int,
            operation: c_int,
        ) -> c_int;
    }
}

/// Safe wrapper for C++ interop
pub struct CppInterop {
    initialized: bool,
}

impl CppInterop {
    /// Create new C++ interop
    pub fn new() -> Self {
        Self {
            initialized: false,
        }
    }

    /// Initialize C++ core
    pub fn init(&mut self, config_path: Option<&str>) -> Result<(), String> {
        if self.initialized {
            return Ok(());
        }

        let config = config_path
            .map(|s| CString::new(s).unwrap())
            .unwrap_or_else(|| CString::new("").unwrap());

        unsafe {
            let result = ffi::zhar_cpp_init(config.as_ptr());
            if result == 0 {
                self.initialized = true;
                Ok(())
            } else {
                Err(format!("Failed to initialize C++ core: {}", result))
            }
        }
    }

    /// Shutdown C++ core
    pub fn shutdown(&mut self) -> Result<(), String> {
        if !self.initialized {
            return Ok(());
        }

        unsafe {
            let result = ffi::zhar_cpp_shutdown();
            if result == 0 {
                self.initialized = false;
                Ok(())
            } else {
                Err(format!("Failed to shutdown C++ core: {}", result))
            }
        }
    }

    /// Execute C++ operation (safe wrapper)
    pub fn execute(&self, operation: &str, data: &str) -> Result<String, String> {
        if !self.initialized {
            return Err("C++ core not initialized".to_string());
        }

        let op = CString::new(operation).map_err(|e| format!("Invalid operation: {}", e))?;
        let dat = CString::new(data).map_err(|e| format!("Invalid data: {}", e))?;

        let mut result_buffer = vec![0u8; 4096];
        let result_ptr = result_buffer.as_mut_ptr() as *mut c_char;

        unsafe {
            let result = ffi::zhar_cpp_execute(
                op.as_ptr(),
                dat.as_ptr(),
                result_ptr,
                result_buffer.len(),
            );

            if result == 0 {
                let c_str = CStr::from_ptr(result_ptr);
                Ok(c_str.to_string_lossy().into_owned())
            } else {
                Err(format!("C++ operation failed: {}", result))
            }
        }
    }

    /// Matrix multiplication (safe wrapper)
    pub fn matrix_multiply(
        &self,
        a: &[f64],
        b: &[f64],
    ) -> Result<Vec<f64>, String> {
        if !self.initialized {
            return Err("C++ core not initialized".to_string());
        }

        if a.len() != b.len() {
            return Err("Matrix dimensions must match".to_string());
        }

        let size = a.len() as c_int;
        let mut result = vec![0.0f64; a.len()];

        unsafe {
            let result_code = ffi::zhar_cpp_matrix_multiply(
                a.as_ptr(),
                b.as_ptr(),
                result.as_mut_ptr(),
                size,
            );

            if result_code == 0 {
                Ok(result)
            } else {
                Err(format!("Matrix multiplication failed: {}", result_code))
            }
        }
    }

    /// SIMD operations (safe wrapper)
    pub fn simd_operations(
        &self,
        data: &[f64],
        operation: SimdOperation,
    ) -> Result<Vec<f64>, String> {
        if !self.initialized {
            return Err("C++ core not initialized".to_string());
        }

        let size = data.len() as c_int;
        let mut result = vec![0.0f64; data.len()];
        let op_code = operation as c_int;

        unsafe {
            let result_code = ffi::zhar_cpp_simd_operations(
                data.as_ptr(),
                result.as_mut_ptr(),
                size,
                op_code,
            );

            if result_code == 0 {
                Ok(result)
            } else {
                Err(format!("SIMD operation failed: {}", result_code))
            }
        }
    }

    /// Check if initialized
    pub fn is_initialized(&self) -> bool {
        self.initialized
    }
}

impl Default for CppInterop {
    fn default() -> Self {
        Self::new()
    }
}

impl Drop for CppInterop {
    fn drop(&mut self) {
        let _ = self.shutdown();
    }
}

/// SIMD operation types
#[repr(C)]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SimdOperation {
    Add = 0,
    Subtract = 1,
    Multiply = 2,
    Divide = 3,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_cpp_interop() {
        let interop = CppInterop::new();
        assert!(!interop.is_initialized());
    }
}

