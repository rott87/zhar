//! Property-based tests for parsers and serialization
//!
//! These tests use proptest to generate arbitrary inputs and verify
//! properties of parsers and serialization.

use proptest::prelude::*;
use zhar_core::bulgarian_support::BulgarianKeywords;

proptest! {
    #[test]
    fn test_keyword_parsing_roundtrip(keyword in "[а-яА-Я]+") {
        let keywords = BulgarianKeywords::new();
        let is_keyword = keywords.is_keyword(&keyword);
        
        // Property: if it's a keyword, translation should work
        if is_keyword {
            let token = keywords.get_keyword_token(&keyword);
            prop_assert!(token.is_some());
        }
    }

    #[test]
    fn test_identifier_validation(identifier in r"[а-яА-Я_][а-яА-Я0-9_]*") {
        let keywords = BulgarianKeywords::new();
        let is_valid = keywords.is_valid_identifier(&identifier);
        
        // Property: valid identifiers should not be keywords
        if is_valid {
            prop_assert!(!keywords.is_keyword(&identifier));
        }
    }

    #[test]
    #[cfg(feature = "serialization")]
    fn test_json_serialization_roundtrip(value in prop::collection::vec(any::<i32>(), 0..100)) {
        use zhar_core::serialization::fast_json_serialize;
        use zhar_core::serialization::fast_json_deserialize;
        
        // Property: serialize and deserialize should be idempotent
        if let Ok(json) = fast_json_serialize(&value) {
            if let Ok(deserialized) = fast_json_deserialize::<Vec<i32>>(&json) {
                prop_assert_eq!(value, deserialized);
            }
        }
    }
}

