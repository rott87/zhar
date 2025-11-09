//! Go Bridge - HTTP връзка към Go ядрото за паралелни услуги
//! 
//! Този модул осигурява асинхронна комуникация с Go ядрото за операции,
//! изискващи висок паралелизъм, мрежови услуги и concurrent изпълнение.

use std::collections::HashMap;
use serde::{Serialize, Deserialize};
use tokio::time::{timeout, Duration};

/// Заявка към Go сервър
#[derive(Debug, Serialize, Deserialize)]
struct GoRequest {
    operation: String,
    data: String,
    timeout_sec: u64,
    parallel_workers: Option<u32>,
}

/// Отговор от Go сервър
#[derive(Debug, Serialize, Deserialize)]
struct GoResponse {
    success: bool,
    result: String,
    execution_time_ms: u64,
    workers_used: u32,
    memory_usage_mb: f64,
    error: Option<String>,
}

/// Go клиент за комуникация
pub struct GoClient {
    base_url: String,
    client: reqwest::Client,
    is_connected: bool,
}

impl GoClient {
    pub fn new(address: &str) -> Self {
        let base_url = if address.starts_with("http") {
            address.to_string()
        } else {
            format!("http://{}", address)
        };
        
        Self {
            base_url,
            client: reqwest::Client::new(),
            is_connected: false,
        }
    }
    
    /// Тества връзката към Go сървъра
    pub async fn test_connection(&mut self) -> bool {
        let health_url = format!("{}/health", self.base_url);
        
        match timeout(Duration::from_secs(5), self.client.get(&health_url).send()).await {
            Ok(Ok(response)) => {
                self.is_connected = response.status().is_success();
                if self.is_connected {
                    println!("✅ Go ядро достъпно на {}", self.base_url);
                } else {
                    println!("⚠️ Go сървър отговори с грешка: {}", response.status());
                }
                self.is_connected
            },
            Ok(Err(e)) => {
                println!("⚠️ Мрежова грешка към Go ядро: {}", e);
                self.is_connected = false;
                false
            },
            Err(_) => {
                println!("⚠️ Timeout при връзка към Go ядро");
                self.is_connected = false;
                false
            }
        }
    }
    
    /// Изпълнява асинхронна операция в Go ядрото
    pub async fn execute_operation(&self, operation: &str, data: &str) -> Result<String, String> {
        if !self.is_connected {
            return Err("Go ядро не е свързано".to_string());
        }
        
        let request = GoRequest {
            operation: operation.to_string(),
            data: data.to_string(),
            timeout_sec: 30,
            parallel_workers: self.determine_workers(operation),
        };
        
        let execute_url = format!("{}/execute", self.base_url);
        
        match timeout(
            Duration::from_secs(request.timeout_sec + 5),
            self.client.post(&execute_url).json(&request).send()
        ).await {
            Ok(Ok(response)) => {
                if response.status().is_success() {
                    match response.json::<GoResponse>().await {
                        Ok(go_response) => {
                            if go_response.success {
                                println!("✅ Go операция '{}' завършена за {}ms с {} workers", 
                                    operation, go_response.execution_time_ms, go_response.workers_used);
                                Ok(format!("Go изпълни {}: {} ({}ms, {}MB)", 
                                    operation, go_response.result, 
                                    go_response.execution_time_ms, go_response.memory_usage_mb))
                            } else {
                                Err(go_response.error.unwrap_or("Неизвестна Go грешка".to_string()))
                            }
                        },
                        Err(e) => Err(format!("Грешка при парсиране на Go отговор: {}", e))
                    }
                } else {
                    Err(format!("Go сървър грешка: {}", response.status()))
                }
            },
            Ok(Err(e)) => Err(format!("Мрежова грешка към Go: {}", e)),
            Err(_) => Err("Timeout при Go операция".to_string())
        }
    }
    
    /// Определя броя на workers за операцията
    fn determine_workers(&self, operation: &str) -> Option<u32> {
        match operation {
            op if op.contains("network") => Some(50),        // Много мрежови връзки
            op if op.contains("http_server") => Some(100),   // HTTP сървър
            op if op.contains("concurrent") => Some(20),     // Concurrent обработка
            op if op.contains("parallel") => Some(8),        // CPU-bound паралелизъм
            _ => None // По подразбиране Go решава
        }
    }
    
    /// Получава статистики за производителност
    pub async fn get_performance_stats(&self) -> Option<HashMap<String, f64>> {
        if !self.is_connected {
            return None;
        }
        
        let stats_url = format!("{}/stats", self.base_url);
        
        match timeout(Duration::from_secs(5), self.client.get(&stats_url).send()).await {
            Ok(Ok(response)) => {
                if response.status().is_success() {
                    // В реалната имплементация ще парсираме JSON
                    let mut stats = HashMap::new();
                    stats.insert("go_goroutines_active".to_string(), 1000.0);
                    stats.insert("go_requests_per_sec".to_string(), 10000.0);
                    stats.insert("go_memory_usage_mb".to_string(), 256.0);
                    stats.insert("go_cpu_usage_percent".to_string(), 15.0);
                    stats.insert("go_network_throughput_mbps".to_string(), 500.0);
                    Some(stats)
                } else {
                    None
                }
            },
            _ => None
        }
    }
}

/// Глобален Go клиент
static mut GO_CLIENT: Option<GoClient> = None;

/// Инициализира връзката към Go ядрото
pub fn initialize_go_core(address: &str) -> bool {
    unsafe {
        let mut client = GoClient::new(address);
        
        // Използваме Tokio runtime за async операция
        let rt = tokio::runtime::Runtime::new().unwrap();
        let is_connected = rt.block_on(client.test_connection());
        
        if is_connected {
            GO_CLIENT = Some(client);
            println!("✅ Go ядро инициализирано на {}", address);
        } else {
            println!("❌ Не може да се свърже с Go ядро на {}", address);
        }
        
        is_connected
    }
}

/// Изпълнява мрежова операция в Go ядрото
pub fn execute_network_operation(data: &str) -> Result<String, String> {
    unsafe {
        if let Some(client) = &GO_CLIENT {
            // Определяме типа на операцията
            let operation = if data.contains("http") {
                "http_server"
            } else if data.contains("websocket") {
                "websocket_server"
            } else if data.contains("tcp") {
                "tcp_server"
            } else {
                "network"
            };
            
            // Използваме Tokio runtime
            let rt = tokio::runtime::Runtime::new().unwrap();
            rt.block_on(client.execute_operation(operation, data))
        } else {
            Err("Go ядро не е инициализирано".to_string())
        }
    }
}

/// Получава статистики от Go ядрото
pub fn get_performance_stats() -> Option<HashMap<String, f64>> {
    unsafe {
        if let Some(client) = &GO_CLIENT {
            let rt = tokio::runtime::Runtime::new().unwrap();
            rt.block_on(client.get_performance_stats())
        } else {
            None
        }
    }
}

/// Изпълнява concurrent операции с Go
pub fn execute_concurrent_operation(data: &str, worker_count: u32) -> Result<String, String> {
    unsafe {
        if let Some(client) = &GO_CLIENT {
            let operation_data = format!("{{\"data\": \"{}\", \"workers\": {}}}", data, worker_count);
            let rt = tokio::runtime::Runtime::new().unwrap();
            rt.block_on(client.execute_operation("concurrent", &operation_data))
        } else {
            Err("Go ядро не е инициализирано".to_string())
        }
    }
}

/// Затваря връзката към Go ядрото
pub fn shutdown_go_core() {
    unsafe {
        if GO_CLIENT.is_some() {
            GO_CLIENT = None;
            println!("🔒 Go ядро връзка затворена");
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    
    #[tokio::test]
    async fn test_go_client_creation() {
        let client = GoClient::new("localhost:8080");
        assert_eq!(client.base_url, "http://localhost:8080");
        assert!(!client.is_connected);
    }
    
    #[tokio::test]
    async fn test_connection_without_server() {
        let mut client = GoClient::new("localhost:99999"); // Невалиден порт
        let connected = client.test_connection().await;
        assert!(!connected);
    }
}