use pyo3::prelude::*;

mod simple_ffi;

// За сега използваме само простичкия модул
pub use simple_ffi::*;

/// Връща версията на модула
#[pyfunction]
fn version() -> String {
    "2.1.0".to_string()
}

/// Python модул
#[pymodule]
fn zhar_core(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(version, m)?)?;
    Ok(())
}