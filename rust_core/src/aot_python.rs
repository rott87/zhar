//! Python bindings за AOT компилация

#[cfg(all(feature = "python-bindings", feature = "jit"))]
use pyo3::prelude::*;
#[cfg(all(feature = "python-bindings", feature = "jit"))]
use crate::aot::{AOTConfig, AOTTarget, compile_to_native};

#[cfg(all(feature = "python-bindings", feature = "jit"))]
#[pyfunction]
#[pyo3(signature = (ir_data, target=None, optimize=None, output_path=None))]
pub fn compile_aot(
    ir_data: &[u8],
    target: Option<&str>,
    optimize: Option<bool>,
    output_path: Option<&str>,
) -> PyResult<Vec<u8>> {
    
    // Парсирай IR данните (очакваме JSON)
    // Забележка: ir_data се използва директно в compile_to_native, не е нужно да се парсира тук
    let _ir_json = std::str::from_utf8(ir_data)
        .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(
            format!("Невалиден UTF-8 в IR данните: {}", e)
        ))?;
    
    // Определи целевата платформа
    let aot_target = match target {
        Some("exe") => AOTTarget::Exe,
        Some("so") => AOTTarget::So,
        Some("dll") => AOTTarget::Dll,
        Some("dylib") => AOTTarget::Dylib,
        Some("native") | None => AOTTarget::Native,
        Some(other) => {
            return Err(PyErr::new::<pyo3::exceptions::PyValueError, _>(
                format!("Неподдържана целева платформа: {}", other)
            ));
        }
    };
    
    // Създай конфигурация
    let config = AOTConfig {
        target: aot_target,
        output_path: output_path.map(|s| s.to_string()),
        optimize: optimize.unwrap_or(true),
        debug: false,
    };
    
    // Компилирай
    let native_code = compile_to_native(ir_data, config)
        .map_err(|e| PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(
            format!("Грешка при AOT компилация: {}", e)
        ))?;
    
    Ok(native_code)
}

#[cfg(all(feature = "python-bindings", feature = "jit"))]
pub fn register_aot_module(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(compile_aot, m)?)?;
    Ok(())
}

