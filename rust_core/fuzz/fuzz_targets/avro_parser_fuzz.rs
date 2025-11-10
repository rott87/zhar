#![no_main]
#[cfg(feature = "fuzz")]
use libfuzzer_sys::fuzz_target;

#[cfg(feature = "fuzz")]
fuzz_target!(|data: &[u8]| {
    // Fuzz Avro parser/decoder
    use zhar_core::serialization::{OptimizedSerializer, SerializationFormat};
    
    let serializer = OptimizedSerializer::new(SerializationFormat::Avro);
    
    // Try to deserialize arbitrary data
    // Note: This is a placeholder - real implementation would use avro-rs
    let _ = serializer.deserialize::<Vec<u8>>(data);
});

