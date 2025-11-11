// Example: Using ЖАР from Rust
// This is a simplified example - see bindings/rust/README.md for full implementation

/*
extern "C" {
    fn zhar_compiler_create() -> *mut std::ffi::c_void;
    fn zhar_compile(compiler: *mut std::ffi::c_void, source: *const i8) -> *mut std::ffi::c_void;
    fn zhar_program_execute(program: *mut std::ffi::c_void) -> i32;
    fn zhar_version() -> *const i8;
}

fn main() {
    unsafe {
        let compiler = zhar_compiler_create();
        let source = std::ffi::CString::new("нека x = 10\nпечат x").unwrap();
        let program = zhar_compile(compiler, source.as_ptr());
        zhar_program_execute(program);
        let version = std::ffi::CStr::from_ptr(zhar_version());
        println!("Version: {:?}", version);
    }
}
*/

// Full example would use bindgen-generated bindings and safe wrappers
// See bindings/rust/README.md for complete implementation


