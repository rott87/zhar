//! Stable C-ABI layer for native backends.
//!
//! This module provides a stable C-ABI interface for:
//! - C/C++ backends
//! - Go backends (via cgo)
//! - Python backends (via ctypes)

use std::ffi::{CStr, CString};
use std::os::raw::{c_char, c_int, c_void};
use std::ptr;

/// C-ABI error codes
#[repr(C)]
pub enum ZharErrorCode {
    Success = 0,
    InvalidInput = 1,
    ParseError = 2,
    RuntimeError = 3,
    OutOfMemory = 4,
}

/// C-ABI result structure
#[repr(C)]
pub struct ZharResult {
    pub error_code: ZharErrorCode,
    pub error_message: *const c_char,
    pub data: *const c_void,
    pub data_size: usize,
}

/// C-ABI tokenizer handle
#[repr(C)]
pub struct ZharTokenizer {
    _private: [u8; 0],
}

/// C-ABI parser handle
#[repr(C)]
pub struct ZharParser {
    _private: [u8; 0],
}

/// C-ABI VM handle
#[repr(C)]
pub struct ZharVM {
    _private: [u8; 0],
}

/// Create tokenizer
#[no_mangle]
pub extern "C" fn zhar_tokenizer_create(source: *const c_char) -> *mut ZharTokenizer {
    if source.is_null() {
        return ptr::null_mut();
    }
    
    unsafe {
        let source_str = match CStr::from_ptr(source).to_str() {
            Ok(s) => s,
            Err(_) => return ptr::null_mut(),
        };
        
        // Create tokenizer (placeholder)
        // In real implementation, this would create a tokenizer
        let tokenizer = Box::new(ZharTokenizer { _private: [] });
        Box::into_raw(tokenizer)
    }
}

/// Destroy tokenizer
#[no_mangle]
pub extern "C" fn zhar_tokenizer_destroy(tokenizer: *mut ZharTokenizer) {
    if !tokenizer.is_null() {
        unsafe {
            let _ = Box::from_raw(tokenizer);
        }
    }
}

/// Tokenize source code
#[no_mangle]
pub extern "C" fn zhar_tokenize(
    tokenizer: *mut ZharTokenizer,
    source: *const c_char,
) -> ZharResult {
    let mut result = ZharResult {
        error_code: ZharErrorCode::Success,
        error_message: ptr::null(),
        data: ptr::null(),
        data_size: 0,
    };
    
    if tokenizer.is_null() || source.is_null() {
        result.error_code = ZharErrorCode::InvalidInput;
        return result;
    }
    
    unsafe {
        let source_str = match CStr::from_ptr(source).to_str() {
            Ok(s) => s,
            Err(_) => {
                result.error_code = ZharErrorCode::InvalidInput;
                return result;
            }
        };
        
        // Tokenize (placeholder)
        // In real implementation, this would tokenize the source
        result.error_code = ZharErrorCode::Success;
    }
    
    result
}

/// Create parser
#[no_mangle]
pub extern "C" fn zhar_parser_create() -> *mut ZharParser {
    // Create parser (placeholder)
    let parser = Box::new(ZharParser { _private: [] });
    Box::into_raw(parser)
}

/// Destroy parser
#[no_mangle]
pub extern "C" fn zhar_parser_destroy(parser: *mut ZharParser) {
    if !parser.is_null() {
        unsafe {
            let _ = Box::from_raw(parser);
        }
    }
}

/// Parse tokens
#[no_mangle]
pub extern "C" fn zhar_parse(
    parser: *mut ZharParser,
    tokens: *const c_void,
    tokens_size: usize,
) -> ZharResult {
    let mut result = ZharResult {
        error_code: ZharErrorCode::Success,
        error_message: ptr::null(),
        data: ptr::null(),
        data_size: 0,
    };
    
    if parser.is_null() || tokens.is_null() {
        result.error_code = ZharErrorCode::InvalidInput;
        return result;
    }
    
    // Parse (placeholder)
    // In real implementation, this would parse the tokens
    result.error_code = ZharErrorCode::Success;
    
    result
}

/// Create VM
#[no_mangle]
pub extern "C" fn zhar_vm_create() -> *mut ZharVM {
    // Create VM (placeholder)
    let vm = Box::new(ZharVM { _private: [] });
    Box::into_raw(vm)
}

/// Destroy VM
#[no_mangle]
pub extern "C" fn zhar_vm_destroy(vm: *mut ZharVM) {
    if !vm.is_null() {
        unsafe {
            let _ = Box::from_raw(vm);
        }
    }
}

/// Execute bytecode
#[no_mangle]
pub extern "C" fn zhar_vm_execute(
    vm: *mut ZharVM,
    bytecode: *const c_void,
    bytecode_size: usize,
) -> ZharResult {
    let mut result = ZharResult {
        error_code: ZharErrorCode::Success,
        error_message: ptr::null(),
        data: ptr::null(),
        data_size: 0,
    };
    
    if vm.is_null() || bytecode.is_null() {
        result.error_code = ZharErrorCode::InvalidInput;
        return result;
    }
    
    // Execute (placeholder)
    // In real implementation, this would execute the bytecode
    result.error_code = ZharErrorCode::Success;
    
    result
}

/// Get last error message
#[no_mangle]
pub extern "C" fn zhar_get_error_message(result: *const ZharResult) -> *const c_char {
    if result.is_null() {
        return ptr::null();
    }
    
    unsafe {
        (*result).error_message
    }
}

/// Free error message
#[no_mangle]
pub extern "C" fn zhar_free_error_message(message: *const c_char) {
    if !message.is_null() {
        unsafe {
            let _ = CString::from_raw(message as *mut c_char);
        }
    }
}

