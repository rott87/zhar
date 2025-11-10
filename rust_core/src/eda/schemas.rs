//! Event-Driven Architecture - Schemas and Serialization
//!
//! This module provides schema management and serialization for events.

use serde::{Deserialize, Serialize};
use std::collections::HashMap;

/// Schema format
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum SchemaFormat {
    /// Protocol Buffers
    Protobuf,
    /// Apache Avro
    Avro,
    /// JSON Schema
    JsonSchema,
}

/// Event schema
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EventSchema {
    pub format: SchemaFormat,
    pub schema_id: String,
    pub version: u32,
    pub schema_content: Vec<u8>,
    pub subject: String,
}

impl EventSchema {
    /// Create new event schema
    pub fn new(
        format: SchemaFormat,
        schema_id: String,
        version: u32,
        schema_content: Vec<u8>,
        subject: String,
    ) -> Self {
        Self {
            format,
            schema_id,
            version,
            schema_content,
            subject,
        }
    }
}

/// Schema registry trait
pub trait SchemaRegistry: Send + Sync {
    /// Get schema by ID
    fn get_schema(&self, schema_id: &str) -> Result<EventSchema, Box<dyn std::error::Error + Send + Sync>>;

    /// Register schema
    fn register_schema(&self, schema: EventSchema) -> Result<String, Box<dyn std::error::Error + Send + Sync>>;

    /// Get latest schema for subject
    fn get_latest_schema(&self, subject: &str) -> Result<EventSchema, Box<dyn std::error::Error + Send + Sync>>;
}

/// Schema serializer trait
pub trait SchemaSerializer: Send + Sync {
    /// Serialize event with schema
    fn serialize<E: Serialize>(&self, event: &E, schema: &EventSchema) -> Result<Vec<u8>, Box<dyn std::error::Error + Send + Sync>>;

    /// Deserialize event with schema
    fn deserialize<'de, E: Deserialize<'de>>(&self, data: &[u8], schema: &EventSchema) -> Result<E, Box<dyn std::error::Error + Send + Sync>>;
}

/// Protobuf serializer
pub struct ProtobufSerializer;

impl SchemaSerializer for ProtobufSerializer {
    fn serialize<E: Serialize>(&self, event: &E, _schema: &EventSchema) -> Result<Vec<u8>, Box<dyn std::error::Error + Send + Sync>> {
        // Use prost for Protobuf serialization
        // This is a placeholder - real implementation would use prost
        serde_json::to_vec(event)
            .map_err(|e| format!("Protobuf serialization error: {}", e).into())
    }

    fn deserialize<'de, E: Deserialize<'de>>(&self, data: &[u8], _schema: &EventSchema) -> Result<E, Box<dyn std::error::Error + Send + Sync>> {
        serde_json::from_slice(data)
            .map_err(|e| format!("Protobuf deserialization error: {}", e).into())
    }
}

/// Avro serializer
pub struct AvroSerializer;

impl SchemaSerializer for AvroSerializer {
    fn serialize<E: Serialize>(&self, event: &E, _schema: &EventSchema) -> Result<Vec<u8>, Box<dyn std::error::Error + Send + Sync>> {
        // Use avro-rs for Avro serialization
        // This is a placeholder - real implementation would use avro-rs
        serde_json::to_vec(event)
            .map_err(|e| format!("Avro serialization error: {}", e).into())
    }

    fn deserialize<'de, E: Deserialize<'de>>(&self, data: &[u8], _schema: &EventSchema) -> Result<E, Box<dyn std::error::Error + Send + Sync>> {
        serde_json::from_slice(data)
            .map_err(|e| format!("Avro deserialization error: {}", e).into())
    }
}

/// Versioned event serializer
pub struct VersionedEventSerializer {
    schemas: HashMap<String, EventSchema>,
    serializer: Box<dyn SchemaSerializer>,
}

impl VersionedEventSerializer {
    /// Create new versioned event serializer
    pub fn new(serializer: Box<dyn SchemaSerializer>) -> Self {
        Self {
            schemas: HashMap::new(),
            serializer,
        }
    }

    /// Register schema for event type
    pub fn register_schema(&mut self, event_type: String, schema: EventSchema) {
        self.schemas.insert(event_type, schema);
    }

    /// Serialize event with versioned schema
    pub fn serialize<E: Serialize>(&self, event: &E, event_type: &str) -> Result<Vec<u8>, Box<dyn std::error::Error + Send + Sync>> {
        let schema = self.schemas.get(event_type)
            .ok_or_else(|| format!("Schema not found for event type: {}", event_type))?;
        
        self.serializer.serialize(event, schema)
    }

    /// Deserialize event with versioned schema
    pub fn deserialize<'de, E: Deserialize<'de>>(&self, data: &[u8], event_type: &str) -> Result<E, Box<dyn std::error::Error + Send + Sync>> {
        let schema = self.schemas.get(event_type)
            .ok_or_else(|| format!("Schema not found for event type: {}", event_type))?;
        
        self.serializer.deserialize(data, schema)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_event_schema() {
        let schema = EventSchema::new(
            SchemaFormat::Protobuf,
            "schema-1".to_string(),
            1,
            b"schema content".to_vec(),
            "test.event".to_string(),
        );
        assert_eq!(schema.schema_id, "schema-1");
        assert_eq!(schema.version, 1);
    }
}

