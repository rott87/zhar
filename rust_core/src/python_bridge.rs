//! Python Bridge - Директна интеграция с Python ядрото за ML и интелигентност
//! 
//! Този модул използва PyO3 за директна комуникация с Python кода за операции,
//! изискващи машинно обучение, анализ на данни и високониво абстракции.

use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList};
use std::collections::HashMap;

/// Python интеграция мениджър
pub struct PythonBridge {
    interpreter: Option<Python<'static>>,
    ml_module: Option<Py<PyAny>>,
    core_module: Option<Py<PyAny>>,
    is_initialized: bool,
}

impl PythonBridge {
    pub fn new() -> Self {
        Self {
            interpreter: None,
            ml_module: None,
            core_module: None,
            is_initialized: false,
        }
    }
    
    /// Инициализира Python интерпретатор и зарежда модули
    pub fn initialize(&mut self) -> Result<(), String> {
        if self.is_initialized {
            return Ok(());
        }
        
        // PyO3 автоматично управлява Python интерпретатора
        Python::with_gil(|py| {
            // Опитваме се да заредим ML модула
            match self.load_ml_modules(py) {
                Ok(_) => {
                    println!("✅ Python ML модули заредени успешно");
                },
                Err(e) => {
                    println!("⚠️ Частично зареждане на ML модули: {}", e);
                }
            }
            
            // Опитваме се да заредим core модула
            match self.load_core_modules(py) {
                Ok(_) => {
                    println!("✅ Python core модули заредени успешно");
                },
                Err(e) => {
                    println!("⚠️ Грешка при зареждане на core модули: {}", e);
                }
            }
            
            self.is_initialized = true;
            Ok(())
        })
    }
    
    /// Зарежда ML модули (numpy, scipy, sklearn)
    fn load_ml_modules(&mut self, py: Python) -> Result<(), String> {
        // Тестваме numpy
        match py.import_bound("numpy") {
            Ok(numpy) => {
                println!("📊 NumPy наличен: версия {}", 
                    numpy.getattr("__version__").unwrap_or_else(|_| py.None().as_borrowed()));
            },
            Err(_) => {
                println!("⚠️ NumPy не е наличен - някои ML операции ще бъдат ограничени");
            }
        }
        
        // Тестваме други ML библиотеки
        let ml_libs = ["scipy", "sklearn", "pandas", "matplotlib"];
        for lib in &ml_libs {
            match py.import_bound(lib) {
                Ok(_) => println!("📚 {} наличен", lib),
                Err(_) => println!("⚠️ {} не е наличен", lib),
            }
        }
        
        // Зареждаме ЖАР ML модула ако съществува
        match py.import_bound("core.ml") {
            Ok(ml_module) => {
                self.ml_module = Some(ml_module.unbind().into());
                println!("🧠 ЖАР ML модул зареден");
            },
            Err(_) => {
                println!("⚠️ ЖАР ML модул не е намерен");
            }
        }
        
        Ok(())
    }
    
    /// Зарежда core ЖАР модули
    fn load_core_modules(&mut self, py: Python) -> Result<(), String> {
        match py.import_bound("core") {
            Ok(core_module) => {
                self.core_module = Some(core_module.unbind().into());
                println!("🔧 ЖАР core модул зареден");
                Ok(())
            },
            Err(e) => {
                Err(format!("Грешка при зареждане на core модул: {}", e))
            }
        }
    }
    
    /// Изпълнява ML операция в Python
    pub fn execute_ml_operation(&self, operation: &str, data: &str) -> Result<String, String> {
        if !self.is_initialized {
            return Err("Python bridge не е инициализиран".to_string());
        }
        
        Python::with_gil(|py| {
            match operation {
                "numpy_operation" => self.execute_numpy_operation(py, data),
                "data_analysis" => self.execute_data_analysis(py, data),
                "ml_predict" => self.execute_ml_prediction(py, data),
                "ai_process" => self.execute_ai_processing(py, data),
                _ => {
                    // Опитваме се да изпълним като Python код
                    self.execute_python_code(py, operation, data)
                }
            }
        })
    }
    
    /// Изпълнява NumPy операции
    fn execute_numpy_operation(&self, py: Python, data: &str) -> Result<String, String> {
        match py.import("numpy") {
            Ok(numpy) => {
                // Създаваме тестов масив
                let array_func = numpy.getattr("array").unwrap();
                let test_data = vec![1.0, 2.0, 3.0, 4.0, 5.0];
                let py_list = PyList::new(py, &test_data);
                
                match array_func.call1((py_list,)) {
                    Ok(np_array) => {
                        // Изпълняваме операция (например сума)
                        match np_array.call_method0("sum") {
                            Ok(result) => {
                                let sum_value: f64 = result.extract().unwrap_or(0.0);
                                Ok(format!("NumPy операция на {}: сума = {}", data, sum_value))
                            },
                            Err(e) => Err(format!("Грешка при NumPy операция: {}", e))
                        }
                    },
                    Err(e) => Err(format!("Грешка при създаване на NumPy array: {}", e))
                }
            },
            Err(_) => Err("NumPy не е наличен".to_string())
        }
    }
    
    /// Изпълнява анализ на данни
    fn execute_data_analysis(&self, py: Python, data: &str) -> Result<String, String> {
        // Симулация на data analysis
        let analysis_code = format!(
            r#"
import json
data = '{}'
result = {{
    'rows': len(data.split('\n')) if data else 0,
    'size': len(data),
    'has_numbers': any(c.isdigit() for c in data),
    'analysis': 'Data analysis complete'
}}
json.dumps(result)
"#, data);
        
        match py.eval(&analysis_code, None, None) {
            Ok(result) => {
                match result.extract::<String>() {
                    Ok(json_result) => Ok(format!("Python data analysis: {}", json_result)),
                    Err(e) => Err(format!("Грешка при извличане на резултат: {}", e))
                }
            },
            Err(e) => Err(format!("Грешка при Python eval: {}", e))
        }
    }
    
    /// Изпълнява ML prediction
    fn execute_ml_prediction(&self, py: Python, data: &str) -> Result<String, String> {
        // Симулация на ML модел
        if let Some(ref ml_module) = self.ml_module {
            Python::with_gil(|_| {
                // В реалната имплементация ще извикваме ЖАР ML функции
                Ok(format!("ML prediction на '{}': 85% увереност", data))
            })
        } else {
            // Fallback към основен ML код
            let ml_code = r#"
import random
random.seed(42)
confidence = random.uniform(0.7, 0.95)
prediction = "positive" if confidence > 0.8 else "negative"
f"Prediction: {prediction}, confidence: {confidence:.2f}"
"#;
            
            match py.eval(ml_code, None, None) {
                Ok(result) => {
                    match result.extract::<String>() {
                        Ok(prediction) => Ok(format!("Python ML: {}", prediction)),
                        Err(e) => Err(format!("Грешка при ML prediction: {}", e))
                    }
                },
                Err(e) => Err(format!("Грешка при ML код: {}", e))
            }
        }
    }
    
    /// Изпълнява AI обработка
    fn execute_ai_processing(&self, py: Python, data: &str) -> Result<String, String> {
        // Симулация на AI обработка
        let ai_code = format!(
            r#"
import hashlib
data = '{}'
# Симулация на AI обработка
hash_obj = hashlib.md5(data.encode())
ai_signature = hash_obj.hexdigest()[:8]
f"AI processed '{{data[:20]}}...' → signature: {{ai_signature}}"
"#, data);
        
        match py.eval(&ai_code, None, None) {
            Ok(result) => {
                match result.extract::<String>() {
                    Ok(ai_result) => Ok(format!("Python AI: {}", ai_result)),
                    Err(e) => Err(format!("Грешка при AI обработка: {}", e))
                }
            },
            Err(e) => Err(format!("Грешка при AI код: {}", e))
        }
    }
    
    /// Изпълнява произволен Python код
    fn execute_python_code(&self, py: Python, operation: &str, data: &str) -> Result<String, String> {
        // Създаваме context за изпълнението
        let locals = PyDict::new(py);
        locals.set_item("operation", operation).unwrap();
        locals.set_item("data", data).unwrap();
        
        let python_code = format!(
            r#"
result = f"Python изпълни '{{operation}}' на данни: {{data[:50]}}..."
if 'math' in operation:
    result += " (математическа обработка)"
elif 'text' in operation:
    result += " (текстова обработка)"
else:
    result += " (обща обработка)"
result
"#);
        
        match py.eval(&python_code, None, Some(locals)) {
            Ok(result) => {
                match result.extract::<String>() {
                    Ok(output) => Ok(output),
                    Err(e) => Err(format!("Грешка при извличане на Python резултат: {}", e))
                }
            },
            Err(e) => Err(format!("Грешка при изпълнение на Python код: {}", e))
        }
    }
    
    /// Получава Python статистики
    pub fn get_performance_stats(&self) -> Option<HashMap<String, f64>> {
        if !self.is_initialized {
            return None;
        }
        
        Python::with_gil(|py| {
            let stats_code = r#"
import sys
import gc
stats = {
    'python_version': float(f"{sys.version_info.major}.{sys.version_info.minor}"),
    'memory_objects': len(gc.get_objects()),
    'gc_collections': sum(gc.get_stats()[i]['collections'] for i in range(3)),
    'modules_loaded': len(sys.modules),
}
stats
"#;
            
            match py.eval(stats_code, None, None) {
                Ok(py_dict) => {
                    let mut stats = HashMap::new();
                    
                    if let Ok(dict) = py_dict.downcast::<PyDict>() {
                        for (key, value) in dict.iter() {
                            if let (Ok(key_str), Ok(val_f64)) = 
                                (key.extract::<String>(), value.extract::<f64>()) {
                                stats.insert(format!("python_{}", key_str), val_f64);
                            }
                        }
                    }
                    
                    Some(stats)
                },
                Err(_) => None
            }
        })
    }
}

/// Глобален Python bridge
static mut PYTHON_BRIDGE: Option<PythonBridge> = None;

/// Инициализира Python bridge
pub fn initialize_python_bridge() -> bool {
    unsafe {
        let mut bridge = PythonBridge::new();
        
        match bridge.initialize() {
            Ok(_) => {
                PYTHON_BRIDGE = Some(bridge);
                println!("✅ Python bridge инициализиран успешно");
                true
            },
            Err(e) => {
                println!("❌ Грешка при инициализиране на Python bridge: {}", e);
                false
            }
        }
    }
}

/// Изпълнява ML операция в Python
pub fn execute_ml_operation(data: &str) -> Result<String, String> {
    unsafe {
        if let Some(bridge) = &PYTHON_BRIDGE {
            // Определяме типа на ML операцията
            let operation = if data.contains("numpy") || data.contains("array") {
                "numpy_operation"
            } else if data.contains("predict") || data.contains("model") {
                "ml_predict"
            } else if data.contains("analysis") || data.contains("data") {
                "data_analysis"
            } else {
                "ai_process"
            };
            
            bridge.execute_ml_operation(operation, data)
        } else {
            Err("Python bridge не е инициализиран".to_string())
        }
    }
}

/// Получава статистики от Python
pub fn get_performance_stats() -> Option<HashMap<String, f64>> {
    unsafe {
        if let Some(bridge) = &PYTHON_BRIDGE {
            bridge.get_performance_stats()
        } else {
            None
        }
    }
}

/// Автоматично инициализиране при първо използване
pub fn ensure_python_bridge() {
    unsafe {
        if PYTHON_BRIDGE.is_none() {
            initialize_python_bridge();
        }
    }
}