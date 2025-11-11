//! Build script за стандартната библиотека
//! 
//! Генерира версионирани ABI headers и проверява feature flags

use std::env;
use std::path::PathBuf;

fn main() {
    println!("cargo:rerun-if-changed=build.rs");
    println!("cargo:rerun-if-changed=ffi/v1/zhar_std_ffi_v1.h");
    println!("cargo:rerun-if-changed=ffi/v2/zhar_std_ffi_v2.h");

    let out_dir = PathBuf::from(env::var("OUT_DIR").unwrap());
    
    // Проверка на feature flags
    let has_abi_v1 = env::var("CARGO_FEATURE_ABI_V1").is_ok();
    let has_abi_v2 = env::var("CARGO_FEATURE_ABI_V2").is_ok();
    
    if has_abi_v1 {
        println!("cargo:warning=Компилиране с ABI v1");
    }
    
    if has_abi_v2 {
        println!("cargo:warning=Компилиране с ABI v2");
    }
    
    if !has_abi_v1 && !has_abi_v2 {
        println!("cargo:warning=Няма избрана ABI версия, използва се v1 по подразбиране");
    }
    
    // Генериране на версия информация
    let version = env::var("CARGO_PKG_VERSION").unwrap();
    let version_file = out_dir.join("version.rs");
    std::fs::write(
        &version_file,
        format!(
            r#"
// Автоматично генериран файл
pub const STD_VERSION: &str = "{}";
pub const STD_ABI_V1_ENABLED: bool = {};
pub const STD_ABI_V2_ENABLED: bool = {};
"#,
            version, has_abi_v1, has_abi_v2
        ),
    )
    .unwrap();
    
    println!("cargo:rustc-env=ZHAR_STD_VERSION={}", version);
}

