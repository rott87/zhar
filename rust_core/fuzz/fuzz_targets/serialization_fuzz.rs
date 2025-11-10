#![no_main]
#[cfg(feature = "fuzz")]
use libfuzzer_sys::fuzz_target;

#[cfg(feature = "fuzz")]
fuzz_target!(|data: &[u8]| {
    // Fuzz serialization/deserialization
    use zhar_core::serialization::{OptimizedSerializer, SerializationFormat};
    
    let serializer = OptimizedSerializer::new(SerializationFormat::Json);
    
    // Try to deserialize arbitrary data
    if let Ok(json_value) = serde_json::from_slice::<serde_json::Value>(data) {
        // Try to serialize back
        let _ = serializer.serialize(&json_value);
    }
});

