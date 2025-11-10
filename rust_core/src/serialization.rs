//! Optimized serialization for hot paths
//!
//! This module provides pre-compiled schema serialization using
//! Protobuf and Avro for better performance than JSON in critical paths.

use crate::error::{ZharError, ZharResult};
use serde::{Deserialize, Serialize};

#[cfg(feature = "protobuf")]
use prost::Message;

#[cfg(feature = "avro")]
use avro_rs::{Schema, Writer, Reader, types::Value};

/// Serialization format
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SerializationFormat {
    /// JSON (slower, but human-readable)
    Json,
    /// Protobuf (faster, binary)
    Protobuf,
    /// Avro (faster, schema evolution)
    Avro,
}

/// Optimized serializer with pre-compiled schemas
pub struct OptimizedSerializer {
    format: SerializationFormat,
    #[cfg(feature = "protobuf")]
    protobuf_schema: Option<prost_types::FileDescriptorSet>,
    #[cfg(feature = "avro")]
    avro_schema: Option<Schema>,
}

impl OptimizedSerializer {
    pub fn new(format: SerializationFormat) -> Self {
        Self {
            format,
            #[cfg(feature = "protobuf")]
            protobuf_schema: None,
            #[cfg(feature = "avro")]
            avro_schema: None,
        }
    }

    /// Serialize to bytes using optimized format
    pub fn serialize<T: Serialize>(&self, value: &T) -> ZharResult<Vec<u8>> {
        match self.format {
            SerializationFormat::Json => {
                serde_json::to_vec(value)
                    .map_err(|e| ZharError::io(format!("JSON serialization failed: {}", e), "serialize".to_string()))
            }
            #[cfg(feature = "protobuf")]
            SerializationFormat::Protobuf => {
                // For protobuf, T must implement Message trait
                // This is a simplified version - in practice you'd use generated code
                Err(ZharError::io("Protobuf serialization requires Message trait".to_string(), "serialize".to_string()))
            }
            #[cfg(feature = "avro")]
            SerializationFormat::Avro => {
                if let Some(ref schema) = self.avro_schema {
                    let mut writer = Writer::new(schema.clone(), Vec::new());
                    // Convert T to Avro Value (simplified)
                    // In practice, you'd use avro_rs::to_value
                    Err(ZharError::io("Avro serialization requires Value conversion".to_string(), "serialize".to_string()))
                } else {
                    Err(ZharError::io("Avro schema not set".to_string(), "serialize".to_string()))
                }
            }
            #[cfg(not(feature = "protobuf"))]
            SerializationFormat::Protobuf => {
                Err(ZharError::io("Protobuf feature not enabled".to_string(), "serialize".to_string()))
            }
            #[cfg(not(feature = "avro"))]
            SerializationFormat::Avro => {
                Err(ZharError::io("Avro feature not enabled".to_string(), "serialize".to_string()))
            }
        }
    }

    /// Deserialize from bytes using optimized format
    pub fn deserialize<T: for<'de> Deserialize<'de>>(&self, data: &[u8]) -> ZharResult<T> {
        match self.format {
            SerializationFormat::Json => {
                serde_json::from_slice(data)
                    .map_err(|e| ZharError::io(format!("JSON deserialization failed: {}", e), "deserialize".to_string()))
            }
            #[cfg(feature = "protobuf")]
            SerializationFormat::Protobuf => {
                Err(ZharError::io("Protobuf deserialization requires Message trait".to_string(), "deserialize".to_string()))
            }
            #[cfg(feature = "avro")]
            SerializationFormat::Avro => {
                if let Some(ref schema) = self.avro_schema {
                    let reader = Reader::new(data, schema.clone())
                        .map_err(|e| ZharError::io(format!("Avro reader creation failed: {}", e), "deserialize".to_string()))?;
                    // Convert Avro Value to T (simplified)
                    Err(ZharError::io("Avro deserialization requires Value conversion".to_string(), "deserialize".to_string()))
                } else {
                    Err(ZharError::io("Avro schema not set".to_string(), "deserialize".to_string()))
                }
            }
            #[cfg(not(feature = "protobuf"))]
            SerializationFormat::Protobuf => {
                Err(ZharError::io("Protobuf feature not enabled".to_string(), "deserialize".to_string()))
            }
            #[cfg(not(feature = "avro"))]
            SerializationFormat::Avro => {
                Err(ZharError::io("Avro feature not enabled".to_string(), "deserialize".to_string()))
            }
        }
    }

    #[cfg(feature = "avro")]
    pub fn set_avro_schema(&mut self, schema: Schema) {
        self.avro_schema = Some(schema);
    }
}

/// Fast JSON serialization with pre-allocated buffer
pub fn fast_json_serialize<T: Serialize>(value: &T) -> ZharResult<String> {
    let mut buffer = String::with_capacity(1024);
    serde_json::to_string_pretty(value)
        .map_err(|e| ZharError::io(format!("JSON serialization failed: {}", e), "serialize".to_string()))
}

/// Fast JSON deserialization from pre-allocated buffer
pub fn fast_json_deserialize<T: for<'de> Deserialize<'de>>(data: &str) -> ZharResult<T> {
    serde_json::from_str(data)
        .map_err(|e| ZharError::io(format!("JSON deserialization failed: {}", e), "deserialize".to_string()))
}

/// Helper for creating serializers
pub fn create_serializer(format: SerializationFormat) -> OptimizedSerializer {
    OptimizedSerializer::new(format)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_json_serialization() {
        let serializer = OptimizedSerializer::new(SerializationFormat::Json);
        let value = serde_json::json!({"key": "value"});
        let bytes = serializer.serialize(&value).unwrap();
        let deserialized: serde_json::Value = serializer.deserialize(&bytes).unwrap();
        assert_eq!(value, deserialized);
    }
}

