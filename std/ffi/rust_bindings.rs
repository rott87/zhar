//! Rust bindings за ЖАР Standard Library FFI ABI
//!
//! Версия: 2.2.6

use std::ffi::{CStr, CString};
use std::os::raw::{c_char, c_void};
use std::ptr;

/// FFI версия
pub const FFI_VERSION: u32 = 0x020206; // 2.2.6

/// Тип на стойност
#[repr(C)]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ValueType {
    Null = 0,
    Bool,
    Int,
    Float,
    String,
    List,
    Dict,
    Function,
    Object,
}

/// Резултат от операция
#[repr(C)]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Result {
    Ok = 0,
    Error,
    NotFound,
    TypeError,
    MemoryError,
}

/// ЖАР стойност
#[repr(C)]
pub struct Value {
    pub type_: ValueType,
    pub as_: ValueUnion,
}

#[repr(C)]
pub union ValueUnion {
    pub bool_val: bool,
    pub int_val: i64,
    pub float_val: f64,
    pub string_val: StringValue,
    pub list_val: ListValue,
    pub dict_val: *mut c_void,
    pub function_val: *mut c_void,
    pub object_val: *mut c_void,
}

#[repr(C)]
pub struct StringValue {
    pub data: *const c_char,
    pub length: usize,
}

#[repr(C)]
pub struct ListValue {
    pub items: *mut c_void,
    pub count: usize,
}

/// Runtime контекст
#[repr(C)]
pub struct RuntimeContext {
    _private: [u8; 0],
}

/// Стандартен модул
#[repr(C)]
pub struct StdModule {
    _private: [u8; 0],
}

/// Callback за алокация
pub type AllocFn = extern "C" fn(size: usize, user_data: *mut c_void) -> *mut c_void;

/// Callback за освобождаване
pub type FreeFn = extern "C" fn(ptr: *mut c_void, user_data: *mut c_void);

/// Callback за логване
pub type LogFn = extern "C" fn(message: *const c_char, length: usize, user_data: *mut c_void);

#[link(name = "zhar_std_ffi")]
extern "C" {
    /// Създава runtime контекст
    pub fn zhar_runtime_create(
        alloc_fn: AllocFn,
        free_fn: FreeFn,
        log_fn: Option<LogFn>,
        user_data: *mut c_void,
    ) -> *mut RuntimeContext;

    /// Унищожава runtime контекст
    pub fn zhar_runtime_destroy(ctx: *mut RuntimeContext);

    /// Задава път към стандартната библиотека
    pub fn zhar_runtime_set_std_path(
        ctx: *mut RuntimeContext,
        path: *const c_char,
    ) -> Result;

    /// Зарежда модул
    pub fn zhar_std_load_module(
        ctx: *mut RuntimeContext,
        module_name: *const c_char,
        out_module: *mut *mut StdModule,
    ) -> Result;

    /// Освобождава модул
    pub fn zhar_std_unload_module(module: *mut StdModule);

    /// Връща име на модул
    pub fn zhar_std_module_get_name(module: *mut StdModule) -> *const c_char;

    /// Връща версия на модул
    pub fn zhar_std_module_get_version(module: *mut StdModule) -> u32;

    /// Взима експорт от модул
    pub fn zhar_std_module_get_export(
        module: *mut StdModule,
        export_name: *const c_char,
        out_value: *mut Value,
    ) -> Result;

    /// Извиква функция
    pub fn zhar_std_call_function(
        ctx: *mut RuntimeContext,
        module: *mut StdModule,
        function_name: *const c_char,
        args: *const Value,
        arg_count: usize,
        out_result: *mut Value,
    ) -> Result;

    /// Създава null стойност
    pub fn zhar_value_null() -> Value;

    /// Създава bool стойност
    pub fn zhar_value_bool(val: bool) -> Value;

    /// Създава int стойност
    pub fn zhar_value_int(val: i64) -> Value;

    /// Създава float стойност
    pub fn zhar_value_float(val: f64) -> Value;

    /// Създава string стойност
    pub fn zhar_value_string(
        ctx: *mut RuntimeContext,
        data: *const c_char,
        length: usize,
    ) -> Value;

    /// Освобождава стойност
    pub fn zhar_value_free(ctx: *mut RuntimeContext, value: *mut Value);

    /// Връща последното съобщение за грешка
    pub fn zhar_get_last_error(ctx: *mut RuntimeContext) -> *const c_char;

    /// Изчиства последната грешка
    pub fn zhar_clear_error(ctx: *mut RuntimeContext);

    /// Връща версия на FFI интерфейса
    pub fn zhar_std_ffi_get_version() -> u32;
}

/// Safe Rust wrapper за RuntimeContext
pub struct RuntimeContextWrapper {
    ctx: *mut RuntimeContext,
}

impl RuntimeContextWrapper {
    /// Създава нов runtime контекст
    pub fn create() -> Self {
        extern "C" fn alloc(size: usize, _user_data: *mut c_void) -> *mut c_void {
            unsafe {
                let layout = std::alloc::Layout::from_size_align(size, 8).unwrap();
                std::alloc::alloc(layout) as *mut c_void
            }
        }

        extern "C" fn free(ptr: *mut c_void, _user_data: *mut c_void) {
            unsafe {
                if !ptr.is_null() {
                    std::alloc::dealloc(
                        ptr as *mut u8,
                        std::alloc::Layout::from_size_align(1, 8).unwrap(),
                    );
                }
            }
        }

        let ctx = unsafe { zhar_runtime_create(alloc, free, None, ptr::null_mut()) };
        if ctx.is_null() {
            panic!("Failed to create runtime context");
        }
        Self { ctx }
    }

    /// Задава път към стандартната библиотека
    pub fn set_std_path(&self, path: &str) -> std::result::Result<(), String> {
        let c_path = CString::new(path).map_err(|e| format!("Invalid path: {}", e))?;
        let result = unsafe { zhar_runtime_set_std_path(self.ctx, c_path.as_ptr()) };
        match result {
            Result::Ok => Ok(()),
            _ => Err(self.get_last_error().to_string()),
        }
    }

    /// Зарежда модул
    pub fn load_module(&self, name: &str) -> std::result::Result<StdModuleWrapper, String> {
        let c_name = CString::new(name).map_err(|e| format!("Invalid module name: {}", e))?;
        let mut module_ptr: *mut StdModule = ptr::null_mut();
        let result = unsafe {
            zhar_std_load_module(self.ctx, c_name.as_ptr(), &mut module_ptr)
        };
        match result {
            Result::Ok => Ok(StdModuleWrapper {
                ctx: self.ctx,
                module: module_ptr,
            }),
            _ => Err(self.get_last_error().to_string()),
        }
    }

    /// Връща последното съобщение за грешка
    pub fn get_last_error(&self) -> &str {
        unsafe {
            let c_str = zhar_get_last_error(self.ctx);
            if c_str.is_null() {
                return "";
            }
            CStr::from_ptr(c_str).to_str().unwrap_or("")
        }
    }
}

impl Drop for RuntimeContextWrapper {
    fn drop(&mut self) {
        unsafe {
            zhar_runtime_destroy(self.ctx);
        }
    }
}

/// Safe Rust wrapper за StdModule
pub struct StdModuleWrapper {
    ctx: *mut RuntimeContext,
    module: *mut StdModule,
}

impl StdModuleWrapper {
    /// Връща име на модул
    pub fn get_name(&self) -> &str {
        unsafe {
            let c_str = zhar_std_module_get_name(self.module);
            if c_str.is_null() {
                return "";
            }
            CStr::from_ptr(c_str).to_str().unwrap_or("")
        }
    }

    /// Извиква функция
    pub fn call_function(
        &self,
        function_name: &str,
        args: &[Value],
    ) -> std::result::Result<Value, String> {
        let c_name = CString::new(function_name)
            .map_err(|e| format!("Invalid function name: {}", e))?;
        let mut result = unsafe { zhar_value_null() };
        let ffi_result = unsafe {
            zhar_std_call_function(
                self.ctx,
                self.module,
                c_name.as_ptr(),
                args.as_ptr(),
                args.len(),
                &mut result,
            )
        };
        match ffi_result {
            Result::Ok => Ok(result),
            _ => {
                let error = unsafe {
                    let c_str = zhar_get_last_error(self.ctx);
                    if c_str.is_null() {
                        "Unknown error".to_string()
                    } else {
                        CStr::from_ptr(c_str).to_str().unwrap_or("Unknown error").to_string()
                    }
                };
                Err(error)
            }
        }
    }
}

impl Drop for StdModuleWrapper {
    fn drop(&mut self) {
        unsafe {
            zhar_std_unload_module(self.module);
        }
    }
}

/// Helper функции за създаване на стойности
impl Value {
    pub fn null() -> Self {
        unsafe { zhar_value_null() }
    }

    pub fn bool(val: bool) -> Self {
        unsafe { zhar_value_bool(val) }
    }

    pub fn int(val: i64) -> Self {
        unsafe { zhar_value_int(val) }
    }

    pub fn float(val: f64) -> Self {
        unsafe { zhar_value_float(val) }
    }

    pub fn string(ctx: *mut RuntimeContext, val: &str) -> Self {
        let c_str = CString::new(val).unwrap();
        unsafe { zhar_value_string(ctx, c_str.as_ptr(), val.len()) }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_version() {
        let version = unsafe { zhar_std_ffi_get_version() };
        assert_eq!(version, FFI_VERSION);
    }
}

