/**
 * ЖАР C++ Core v3 - Rust Bindings
 * 
 * Safe wrapper над C ABI
 */

use std::ffi::{CStr, CString};
use std::os::raw::{c_char, c_int, c_uint, c_void};
use std::ptr;

// C ABI types (from c_abi_v3.h)
#[repr(C)]
pub struct ZharV3Error {
    pub code: c_uint,
    pub start_line: c_uint,
    pub start_col: c_uint,
    pub end_line: c_uint,
    pub end_col: c_uint,
    pub message: *const c_char,
    pub note_count: usize,
    pub note_messages: *const *const c_char,
}

#[repr(C)]
pub struct ZharV3Result {
    pub success: c_int,
    pub zir_program: *mut c_void,
    pub error: ZharV3Error,
}

// Opaque handles
pub type ZharV3CompilerHandle = *mut c_void;
pub type ZharV3ZirProgramHandle = *mut c_void;
pub type ZharV3ResultHandle = *mut c_void;

// C ABI functions
#[link(name = "zhar_core_v3")]
extern "C" {
    fn zhar_v3_compiler_create() -> ZharV3CompilerHandle;
    fn zhar_v3_compiler_destroy(compiler: ZharV3CompilerHandle);
    fn zhar_v3_compile_to_zir(
        compiler: ZharV3CompilerHandle,
        source: *const c_char,
    ) -> ZharV3ResultHandle;
    fn zhar_v3_result_destroy(result: ZharV3ResultHandle);
    fn zhar_v3_result_get(result: ZharV3ResultHandle) -> ZharV3Result;
    fn zhar_v3_zir_program_destroy(program: ZharV3ZirProgramHandle);
    fn zhar_v3_zir_execute(program: ZharV3ZirProgramHandle) -> c_int;
    fn zhar_v3_version() -> *const c_char;
}

// Safe Rust wrapper
pub struct Compiler {
    handle: ZharV3CompilerHandle,
}

impl Compiler {
    pub fn new() -> Result<Self, String> {
        let handle = unsafe { zhar_v3_compiler_create() };
        if handle.is_null() {
            return Err("Failed to create compiler".to_string());
        }
        Ok(Compiler { handle })
    }

    pub fn compile(&self, source: &str) -> Result<ZirProgram, CompileError> {
        let c_source = CString::new(source).map_err(|e| CompileError {
            code: 0,
            message: format!("Invalid source string: {}", e),
            span: None,
        })?;

        let result_handle = unsafe { zhar_v3_compile_to_zir(self.handle, c_source.as_ptr()) };
        if result_handle.is_null() {
            return Err(CompileError {
                code: 0,
                message: "Compilation failed".to_string(),
                span: None,
            });
        }

        let result = unsafe { zhar_v3_result_get(result_handle) };
        unsafe { zhar_v3_result_destroy(result_handle) };

        if result.success != 0 {
            Ok(ZirProgram {
                handle: result.zir_program as ZharV3ZirProgramHandle,
            })
        } else {
            let message = unsafe {
                CStr::from_ptr(result.error.message)
                    .to_string_lossy()
                    .into_owned()
            };
            Err(CompileError {
                code: result.error.code,
                message,
                span: Some(Span {
                    start_line: result.error.start_line,
                    start_col: result.error.start_col,
                    end_line: result.error.end_line,
                    end_col: result.error.end_col,
                }),
            })
        }
    }
}

impl Drop for Compiler {
    fn drop(&mut self) {
        unsafe {
            zhar_v3_compiler_destroy(self.handle);
        }
    }
}

pub struct ZirProgram {
    handle: ZharV3ZirProgramHandle,
}

impl ZirProgram {
    pub fn execute(&self) -> Result<(), String> {
        let result = unsafe { zhar_v3_zir_execute(self.handle) };
        if result == 0 {
            Ok(())
        } else {
            Err("Execution failed".to_string())
        }
    }
}

impl Drop for ZirProgram {
    fn drop(&mut self) {
        unsafe {
            zhar_v3_zir_program_destroy(self.handle);
        }
    }
}

#[derive(Debug, Clone)]
pub struct Span {
    pub start_line: u32,
    pub start_col: u32,
    pub end_line: u32,
    pub end_col: u32,
}

#[derive(Debug, Clone)]
pub struct CompileError {
    pub code: u32,
    pub message: String,
    pub span: Option<Span>,
}

impl std::fmt::Display for CompileError {
    fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
        if let Some(span) = &self.span {
            write!(
                f,
                "Error {}: {} at {}:{}",
                self.code, self.message, span.start_line, span.start_col
            )
        } else {
            write!(f, "Error {}: {}", self.code, self.message)
        }
    }
}

impl std::error::Error for CompileError {}

pub fn version() -> String {
    unsafe {
        CStr::from_ptr(zhar_v3_version())
            .to_string_lossy()
            .into_owned()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_version() {
        let v = version();
        assert_eq!(v, "3.0.0");
    }

    #[test]
    fn test_compile_number() {
        let compiler = Compiler::new().unwrap();
        let result = compiler.compile("123");
        assert!(result.is_ok());
    }

    #[test]
    fn test_compile_addition() {
        let compiler = Compiler::new().unwrap();
        let result = compiler.compile("1 + 2");
        assert!(result.is_ok());
    }
}


