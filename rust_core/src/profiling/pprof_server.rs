//! pprof HTTP server for production profiling
//!
//! This module provides an HTTP server for pprof endpoints in production.

use crate::profiling::production_profiler::ProductionProfiler;
use std::sync::Arc;
use tokio::sync::RwLock;
use std::time::Duration;

/// pprof HTTP server for production profiling
#[cfg(feature = "profiling")]
pub struct PprofServer {
    profiler: Arc<RwLock<ProductionProfiler>>,
    port: u16,
    server_handle: Option<tokio::task::JoinHandle<()>>,
}

#[cfg(feature = "profiling")]
impl PprofServer {
    /// Create new pprof server
    pub fn new(port: u16) -> Self {
        Self {
            profiler: Arc::new(RwLock::new(ProductionProfiler::new())),
            port,
            server_handle: None,
        }
    }

    /// Start pprof HTTP server
    pub async fn start(&mut self) -> Result<(), Box<dyn std::error::Error>> {
        use tokio::net::TcpListener;
        use tokio::io::{AsyncReadExt, AsyncWriteExt};

        let listener = TcpListener::bind(format!("0.0.0.0:{}", self.port)).await?;
        let profiler = Arc::clone(&self.profiler);
        let port = self.port;

        let handle = tokio::spawn(async move {
            loop {
                match listener.accept().await {
                    Ok((mut stream, _)) => {
                        let profiler = Arc::clone(&profiler);
                        tokio::spawn(async move {
                            let mut buffer = [0; 4096];
                            if let Ok(n) = stream.read(&mut buffer).await {
                                let request = String::from_utf8_lossy(&buffer[..n]);
                                
                                // Parse request path
                                let path = request
                                    .lines()
                                    .next()
                                    .and_then(|line| line.split_whitespace().nth(1));

                                let response = match path {
                                    Some("/debug/pprof/profile") => {
                                        // CPU profile
                                        let mut profiler = profiler.write().await;
                                        profiler.start_cpu_profiling(100)?;
                                        tokio::time::sleep(Duration::from_secs(30)).await;
                                        match profiler.stop_cpu_profiling() {
                                            Ok(data) => {
                                                format!(
                                                    "HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: {}\r\n\r\n",
                                                    data.len()
                                                )
                                                .into_bytes()
                                            },
                                            Err(_) => b"HTTP/1.1 500 Internal Server Error\r\n\r\n".to_vec(),
                                        }
                                    },
                                    Some("/debug/pprof/heap") => {
                                        // Heap profile
                                        let mut profiler = profiler.write().await;
                                        match profiler.stop_cpu_profiling() {
                                            Ok(data) => {
                                                format!(
                                                    "HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: {}\r\n\r\n",
                                                    data.len()
                                                )
                                                .into_bytes()
                                            },
                                            Err(_) => b"HTTP/1.1 500 Internal Server Error\r\n\r\n".to_vec(),
                                        }
                                    },
                                    Some("/debug/pprof/") => {
                                        // pprof index page
                                        b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n<html><body><h1>pprof endpoints</h1><ul><li><a href=\"/debug/pprof/profile\">CPU profile</a></li><li><a href=\"/debug/pprof/heap\">Heap profile</a></li></ul></body></html>".to_vec()
                                    },
                                    _ => b"HTTP/1.1 404 Not Found\r\n\r\n".to_vec(),
                                };

                                let _ = stream.write_all(&response).await;
                            }
                        });
                    },
                    Err(e) => {
                        eprintln!("Error accepting connection: {}", e);
                    },
                }
            }
        });

        self.server_handle = Some(handle);
        Ok(())
    }

    /// Stop pprof server
    pub async fn stop(&mut self) {
        if let Some(handle) = self.server_handle.take() {
            handle.abort();
        }
    }

    /// Get port
    pub fn port(&self) -> u16 {
        self.port
    }
}

#[cfg(not(feature = "profiling"))]
/// Dummy implementation when profiling feature is disabled
pub struct PprofServer {
    port: u16,
}

#[cfg(not(feature = "profiling"))]
impl PprofServer {
    pub fn new(port: u16) -> Self {
        Self { port }
    }

    pub async fn start(&mut self) -> Result<(), Box<dyn std::error::Error>> {
        Ok(())
    }

    pub async fn stop(&mut self) {}

    pub fn port(&self) -> u16 {
        self.port
    }
}

