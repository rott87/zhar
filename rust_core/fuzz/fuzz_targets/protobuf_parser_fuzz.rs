#![no_main]
#[cfg(feature = "fuzz")]
use libfuzzer_sys::fuzz_target;

#[cfg(feature = "fuzz")]
fuzz_target!(|data: &[u8]| {
    // Fuzz Protobuf parser/decoder
    use zhar_core::serialization::{OptimizedSerializer, SerializationFormat};
    
    let serializer = OptimizedSerializer::new(SerializationFormat::Protobuf);
    
    // Try to deserialize arbitrary data
    // Note: This is a placeholder - real implementation would use prost
    let _ = serializer.deserialize::<Vec<u8>>(data);
});

