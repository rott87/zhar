//! FFI Адаптер за централизирано управление на всички ядра
//! 
//! Този модул осигурява унифициран интерфейс за комуникация между:
//! - C++ ядро (висока производителност)
//! - Go ядро (паралелни услуги)  
//! - Python ядро (ML и интелигентност)
//! - Rust ядро (безопасност)

use serde::{Serialize, Deserialize};
use std::collections::HashMap;
use std::sync::{Arc, Mutex};

/// Тип на ядрото
#[derive(Debug, Clone, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum CoreType {
    Rust,    // Безопасност и памет
    Cpp,     // Производителност 
    Go,      // Паралелизъм и мрежа
    Python,  // ML и интелигентност
}

/// Статус на ядрото
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CoreStatus {
    pub core_type: CoreType,
    pub is_active: bool,
    pub last_ping: Option<std::time::SystemTime>,
    pub performance_score: f64,
    pub error_count: u32,
}

/// Заявка към ядро
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CoreRequest {
    pub operation: String,
    pub data: String,
    pub priority: u8,  // 1-10
    pub timeout_ms: u64,
    pub requires_cpp: bool,
    pub requires_go: bool,
    pub requires_ml: bool,
}

/// Отговор от ядро
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CoreResponse {
    pub success: bool,
    pub result: String,
    pub execution_time_ms: u64,
    pub core_used: CoreType,
    pub memory_used_bytes: u64,
    pub error_message: Option<String>,
}

/// Централизиран FFI мениджър
pub struct FFIManager {
    cores: Arc<Mutex<HashMap<CoreType, CoreStatus>>>,
    request_queue: Arc<Mutex<Vec<CoreRequest>>>,
    performance_history: Arc<Mutex<Vec<CoreResponse>>>,
}

impl FFIManager {
    pub fn new() -> Self {
        let mut cores = HashMap::new();
        
        // Инициализиране на всички ядра като неактивни
        cores.insert(CoreType::Rust, CoreStatus {
            core_type: CoreType::Rust,
            is_active: true,  // Rust е винаги активно
            last_ping: Some(std::time::SystemTime::now()),
            performance_score: 9.0,
            error_count: 0,
        });
        
        cores.insert(CoreType::Cpp, CoreStatus {
            core_type: CoreType::Cpp,
            is_active: false,
            last_ping: None,
            performance_score: 10.0,  // Най-висока производителност
            error_count: 0,
        });
        
        cores.insert(CoreType::Go, CoreStatus {
            core_type: CoreType::Go,
            is_active: false,
            last_ping: None,
            performance_score: 8.5,  // Отлична за паралелизъм
            error_count: 0,
        });
        
        cores.insert(CoreType::Python, CoreStatus {
            core_type: CoreType::Python,
            is_active: true,  // Python е винаги налично
            last_ping: Some(std::time::SystemTime::now()),
            performance_score: 6.0,  // По-бавно, но гъвкаво
            error_count: 0,
        });
        
        Self {
            cores: Arc::new(Mutex::new(cores)),
            request_queue: Arc::new(Mutex::new(Vec::new())),
            performance_history: Arc::new(Mutex::new(Vec::new())),
        }
    }
    
    /// Регистрира ядро като активно
    pub fn register_core(&self, core_type: CoreType) -> Result<(), String> {
        let mut cores = self.cores.lock().unwrap();
        
        if let Some(status) = cores.get_mut(&core_type) {
            status.is_active = true;
            status.last_ping = Some(std::time::SystemTime::now());
            status.error_count = 0;
            println!("✅ Ядро {:?} регистрирано успешно", core_type);
            Ok(())
        } else {
            Err(format!("Неизвестно ядро: {:?}", core_type))
        }
    }
    
    /// Избира най-подходящото ядро за заявка
    pub fn select_optimal_core(&self, request: &CoreRequest) -> CoreType {
        let cores = self.cores.lock().unwrap();
        
        // Специфични изисквания
        if request.requires_cpp && cores.get(&CoreType::Cpp).map_or(false, |c| c.is_active) {
            return CoreType::Cpp;
        }
        
        if request.requires_go && cores.get(&CoreType::Go).map_or(false, |c| c.is_active) {
            return CoreType::Go;
        }
        
        if request.requires_ml {
            return CoreType::Python;  // ML винаги към Python
        }
        
        // Автоматичен избор базиран на операция
        match request.operation.as_str() {
            // Високопроизводителни операции → C++
            op if op.contains("math") || op.contains("matrix") || op.contains("simd") => {
                if cores.get(&CoreType::Cpp).map_or(false, |c| c.is_active) {
                    CoreType::Cpp
                } else {
                    CoreType::Rust  // Fallback
                }
            },
            
            // Мрежови и паралелни операции → Go
            op if op.contains("network") || op.contains("http") || op.contains("concurrent") => {
                if cores.get(&CoreType::Go).map_or(false, |c| c.is_active) {
                    CoreType::Go
                } else {
                    CoreType::Rust  // Fallback
                }
            },
            
            // ML и данни → Python
            op if op.contains("ml") || op.contains("ai") || op.contains("data") => {
                CoreType::Python
            },
            
            // По подразбиране → Rust (най-безопасно)
            _ => CoreType::Rust
        }
    }
    
    /// Изпълнява заявка
    pub async fn execute_request(&self, request: CoreRequest) -> CoreResponse {
        let start_time = std::time::Instant::now();
        let selected_core = self.select_optimal_core(&request);
        
        println!("🔄 Изпълнява '{}' на {:?} ядро", request.operation, selected_core);
        
        // Симулация на изпълнение (в реалната имплементация тук ще има FFI извиквания)
        let result = match selected_core {
            CoreType::Cpp => format!("C++ изпълни: {}", request.operation),
            CoreType::Go => format!("Go изпълни: {}", request.operation),
            CoreType::Python => format!("Python изпълни: {}", request.operation),
            CoreType::Rust => format!("Rust изпълни: {}", request.operation),
        };
        
        let execution_time = start_time.elapsed().as_millis() as u64;
        
        let response = CoreResponse {
            success: true,
            result,
            execution_time_ms: execution_time,
            core_used: selected_core,
            memory_used_bytes: 1024, // Симулация
            error_message: None,
        };
        
        // Запазване в историята
        self.performance_history.lock().unwrap().push(response.clone());
        
        response
    }
    
    /// Получава статистики за всички ядра
    pub fn get_core_statistics(&self) -> HashMap<CoreType, CoreStatus> {
        self.cores.lock().unwrap().clone()
    }
    
    /// Получава performance история
    pub fn get_performance_history(&self) -> Vec<CoreResponse> {
        self.performance_history.lock().unwrap().clone()
    }
    
    /// Health check за всички ядра
    pub async fn health_check(&self) -> HashMap<CoreType, bool> {
        let mut results = HashMap::new();
        let cores = self.cores.lock().unwrap();
        
        for (core_type, status) in cores.iter() {
            let is_healthy = status.is_active && 
                status.error_count < 10 &&
                status.last_ping.map_or(false, |ping| {
                    ping.elapsed().unwrap_or_default().as_secs() < 30
                });
            
            results.insert(core_type.clone(), is_healthy);
        }
        
        results
    }
}

impl Default for FFIManager {
    fn default() -> Self {
        Self::new()
    }
}

/// Глобален FFI мениджър инстанция
lazy_static::lazy_static! {
    pub static ref GLOBAL_FFI_MANAGER: FFIManager = FFIManager::new();
}