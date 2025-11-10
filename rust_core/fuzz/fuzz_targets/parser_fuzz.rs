#![no_main]
#[cfg(feature = "fuzz")]
use libfuzzer_sys::fuzz_target;

#[cfg(feature = "fuzz")]
fuzz_target!(|data: &[u8]| {
    // Fuzz parser with arbitrary input
    if let Ok(input) = std::str::from_utf8(data) {
        // Try to parse as ЖАР code
        // This is a placeholder - real implementation would use actual parser
        let keywords = zhar_core::bulgarian_support::BulgarianKeywords::new();
        // Test keyword parsing
        let _ = keywords.is_keyword(input);
        // Parse input (placeholder)
    }
});

