#![no_main]
#[cfg(feature = "fuzz")]
use libfuzzer_sys::fuzz_target;

#[cfg(feature = "fuzz")]
fuzz_target!(|data: &[u8]| {
    use zhar_core::debugging::fuzz_targets::ProtobufDecoderFuzzTarget;
    
    let target = ProtobufDecoderFuzzTarget;
    let _ = target.fuzz(data);
});

