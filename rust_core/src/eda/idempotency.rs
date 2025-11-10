//! Event-Driven Architecture - Idempotency and Ordering
//!
//! This module provides idempotency and ordering guarantees for events.

use crate::eda::events::{Event, EventMetadata};
use crate::error::ZharResult;
use std::collections::HashMap;
use std::sync::Arc;
use std::time::{Duration, SystemTime, UNIX_EPOCH};
use tokio::sync::RwLock;

/// Deduplication store trait
pub trait DeduplicationStore: Send + Sync {
    /// Check if event ID was already processed
    fn is_processed(&self, event_id: &str) -> ZharResult<bool>;

    /// Mark event as processed
    fn mark_processed(&self, event_id: &str, ttl: Option<Duration>) -> ZharResult<()>;

    /// Get business identifier hash for ordering
    fn get_business_id_hash(&self, business_id: &str) -> ZharResult<Option<u64>>;
}

/// In-memory deduplication store
pub struct InMemoryDeduplicationStore {
    processed: Arc<RwLock<HashMap<String, SystemTime>>>,
    business_ids: Arc<RwLock<HashMap<String, u64>>>,
}

impl InMemoryDeduplicationStore {
    /// Create new in-memory deduplication store
    pub fn new() -> Self {
        Self {
            processed: Arc::new(RwLock::new(HashMap::new())),
            business_ids: Arc::new(RwLock::new(HashMap::new())),
        }
    }

    /// Cleanup expired entries
    pub async fn cleanup(&self, max_age: Duration) {
        let mut processed = self.processed.write().await;
        let now = SystemTime::now();
        processed.retain(|_, timestamp| {
            now.duration_since(*timestamp).unwrap_or(Duration::ZERO) < max_age
        });
    }
}

impl DeduplicationStore for InMemoryDeduplicationStore {
    fn is_processed(&self, event_id: &str) -> ZharResult<bool> {
        let processed = self.processed.blocking_read();
        Ok(processed.contains_key(event_id))
    }

    fn mark_processed(&self, event_id: &str, ttl: Option<Duration>) -> ZharResult<()> {
        let mut processed = self.processed.blocking_write();
        processed.insert(event_id.to_string(), SystemTime::now());
        Ok(())
    }

    fn get_business_id_hash(&self, business_id: &str) -> ZharResult<Option<u64>> {
        let business_ids = self.business_ids.blocking_read();
        Ok(business_ids.get(business_id).copied())
    }
}

/// RocksDB deduplication store
#[cfg(feature = "rocksdb-store")]
pub struct RocksDBDeduplicationStore {
    db: Arc<rocksdb::DB>,
}

#[cfg(feature = "rocksdb-store")]
impl RocksDBDeduplicationStore {
    /// Create new RocksDB deduplication store
    pub fn new(path: &str) -> ZharResult<Self> {
        let db = rocksdb::DB::open_default(path)
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to open RocksDB: {}", e),
                format!("Грешка при отваряне на RocksDB: {}", e),
            ))?;

        Ok(Self {
            db: Arc::new(db),
        })
    }
}

#[cfg(feature = "rocksdb-store")]
impl DeduplicationStore for RocksDBDeduplicationStore {
    fn is_processed(&self, event_id: &str) -> ZharResult<bool> {
        let key = format!("event:{}", event_id);
        match self.db.get(key.as_bytes()) {
            Ok(Some(_)) => Ok(true),
            Ok(None) => Ok(false),
            Err(e) => Err(crate::error::ZharError::runtime(
                format!("RocksDB error: {}", e),
                format!("Грешка в RocksDB: {}", e),
            )),
        }
    }

    fn mark_processed(&self, event_id: &str, ttl: Option<Duration>) -> ZharResult<()> {
        let key = format!("event:{}", event_id);
        let value = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_secs()
            .to_be_bytes();

        self.db.put(key.as_bytes(), value)
            .map_err(|e| crate::error::ZharError::runtime(
                format!("RocksDB error: {}", e),
                format!("Грешка в RocksDB: {}", e),
            ))?;

        Ok(())
    }

    fn get_business_id_hash(&self, business_id: &str) -> ZharResult<Option<u64>> {
        let key = format!("business:{}", business_id);
        match self.db.get(key.as_bytes()) {
            Ok(Some(value)) => {
                let hash = u64::from_be_bytes(
                    value.as_slice().try_into()
                        .map_err(|_| crate::error::ZharError::runtime(
                            "Invalid hash value".to_string(),
                            "Невалидна стойност на хеш".to_string(),
                        ))?
                );
                Ok(Some(hash))
            },
            Ok(None) => Ok(None),
            Err(e) => Err(crate::error::ZharError::runtime(
                format!("RocksDB error: {}", e),
                format!("Грешка в RocksDB: {}", e),
            )),
        }
    }
}

/// Redis deduplication store
#[cfg(feature = "redis-store")]
pub struct RedisDeduplicationStore {
    client: Arc<redis::Client>,
}

#[cfg(feature = "redis-store")]
impl RedisDeduplicationStore {
    /// Create new Redis deduplication store
    pub async fn new(url: &str) -> ZharResult<Self> {
        let client = redis::Client::open(url)
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to connect to Redis: {}", e),
                format!("Грешка при свързване с Redis: {}", e),
            ))?;

        Ok(Self {
            client: Arc::new(client),
        })
    }
}

#[cfg(feature = "redis-store")]
impl DeduplicationStore for RedisDeduplicationStore {
    fn is_processed(&self, event_id: &str) -> ZharResult<bool> {
        let mut conn = self.client.get_async_connection().await
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to get Redis connection: {}", e),
                format!("Грешка при получаване на Redis връзка: {}", e),
            ))?;

        let key = format!("event:{}", event_id);
        let exists: bool = redis::cmd("EXISTS")
            .arg(&key)
            .query_async(&mut conn)
            .await
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Redis error: {}", e),
                format!("Грешка в Redis: {}", e),
            ))?;

        Ok(exists)
    }

    fn mark_processed(&self, event_id: &str, ttl: Option<Duration>) -> ZharResult<()> {
        let mut conn = self.client.get_async_connection().await
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to get Redis connection: {}", e),
                format!("Грешка при получаване на Redis връзка: {}", e),
            ))?;

        let key = format!("event:{}", event_id);
        let value = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_secs();

        if let Some(ttl) = ttl {
            redis::cmd("SETEX")
                .arg(&key)
                .arg(ttl.as_secs())
                .arg(value)
                .query_async(&mut conn)
                .await
                .map_err(|e| crate::error::ZharError::runtime(
                    format!("Redis error: {}", e),
                    format!("Грешка в Redis: {}", e),
                ))?;
        } else {
            redis::cmd("SET")
                .arg(&key)
                .arg(value)
                .query_async(&mut conn)
                .await
                .map_err(|e| crate::error::ZharError::runtime(
                    format!("Redis error: {}", e),
                    format!("Грешка в Redis: {}", e),
                ))?;
        }

        Ok(())
    }

    fn get_business_id_hash(&self, business_id: &str) -> ZharResult<Option<u64>> {
        let mut conn = self.client.get_async_connection().await
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to get Redis connection: {}", e),
                format!("Грешка при получаване на Redis връзка: {}", e),
            ))?;

        let key = format!("business:{}", business_id);
        let hash: Option<u64> = redis::cmd("GET")
            .arg(&key)
            .query_async(&mut conn)
            .await
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Redis error: {}", e),
                format!("Грешка в Redis: {}", e),
            ))?;

        Ok(hash)
    }
}

/// Idempotent event processor
pub struct IdempotentEventProcessor<S: DeduplicationStore> {
    store: Arc<S>,
}

impl<S: DeduplicationStore> IdempotentEventProcessor<S> {
    /// Create new idempotent event processor
    pub fn new(store: Arc<S>) -> Self {
        Self { store }
    }

    /// Process event with idempotency check
    pub fn process<E: Event, F>(&self, event: E, handler: F) -> ZharResult<()>
    where
        F: FnOnce(E) -> ZharResult<()>,
    {
        let event_id = event.metadata().event_id.clone();

        // Check if already processed
        if self.store.is_processed(&event_id)? {
            return Ok(()); // Already processed, skip
        }

        // Process event
        handler(event)?;

        // Mark as processed
        self.store.mark_processed(&event_id, Some(Duration::from_secs(3600)))?;

        Ok(())
    }

    /// Get hash for business identifier (for ordering)
    pub fn get_business_id_hash(&self, business_id: &str) -> ZharResult<u64> {
        if let Some(hash) = self.store.get_business_id_hash(business_id)? {
            Ok(hash)
        } else {
            // Generate hash from business ID
            use std::collections::hash_map::DefaultHasher;
            use std::hash::{Hash, Hasher};

            let mut hasher = DefaultHasher::new();
            business_id.hash(&mut hasher);
            let hash = hasher.finish();

            Ok(hash)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_in_memory_deduplication() {
        let store = InMemoryDeduplicationStore::new();
        assert!(!store.is_processed("event-1").unwrap());
        store.mark_processed("event-1", None).unwrap();
        assert!(store.is_processed("event-1").unwrap());
    }
}

