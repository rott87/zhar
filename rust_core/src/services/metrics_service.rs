//! Lightweight metrics aggregator (placeholder for Prometheus exporter).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

#[derive(Clone, Default)]
pub struct MetricsService {
    counters: Arc<Mutex<HashMap<String, f64>>>,
    histograms: Arc<Mutex<HashMap<String, Vec<f64>>>>,
}

impl MetricsService {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn inc_counter(&self, name: impl Into<String>, value: f64) {
        let mut map = self.counters.lock().unwrap();
        *map.entry(name.into()).or_insert(0.0) += value;
    }

    pub fn observe_latency(&self, name: impl Into<String>, value: f64) {
        let mut map = self.histograms.lock().unwrap();
        map.entry(name.into()).or_default().push(value);
    }

    pub fn snapshot(&self) -> MetricsSnapshot {
        MetricsSnapshot {
            counters: self.counters.lock().unwrap().clone(),
            histograms: self.histograms.lock().unwrap().clone(),
        }
    }
}

pub struct MetricsSnapshot {
    pub counters: HashMap<String, f64>,
    pub histograms: HashMap<String, Vec<f64>>,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn aggregates_counters() {
        let svc = MetricsService::new();
        svc.inc_counter("requests_total", 1.0);
        svc.inc_counter("requests_total", 2.0);
        assert_eq!(svc.snapshot().counters["requests_total"], 3.0);
    }
}

