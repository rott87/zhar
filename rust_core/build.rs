//! Build script for generating C ABI headers with cbindgen

fn main() {
    // Generate C ABI header with cbindgen
    let crate_dir = std::env::var("CARGO_MANIFEST_DIR").unwrap();
    
    // Create include directory if it doesn't exist
    std::fs::create_dir_all(format!("{}/include", crate_dir)).unwrap_or_else(|_| {});
    
    // Generate C ABI header
    match cbindgen::Builder::new()
        .with_crate(&crate_dir)
        .with_config(cbindgen::Config::from_file("cbindgen.toml").unwrap_or_default())
        .generate()
    {
        Ok(bindings) => {
            bindings.write_to_file(format!("{}/include/zhar_core_abi.h", crate_dir));
        }
        Err(e) => {
            eprintln!("Warning: Failed to generate C ABI header: {}", e);
            eprintln!("Note: cbindgen is optional. Install with: cargo install cbindgen");
        }
    }
    
    // Tell cargo to rerun this build script if cbindgen.toml changes
    println!("cargo:rerun-if-changed=cbindgen.toml");
    println!("cargo:rerun-if-changed=src/interop");
}

