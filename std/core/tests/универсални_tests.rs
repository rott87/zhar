//! Unit tests за универсални функции

use zhar_std_core::универсални::*;
use std::collections::HashMap;

#[test]
fn test_дължина() {
    assert_eq!(дължина("здравей"), 7);
    assert_eq!(дължина(&vec![1, 2, 3]), 3);
    
    let mut речник = HashMap::new();
    речник.insert("а", 1);
    речник.insert("б", 2);
    assert_eq!(дължина(&речник), 2);
}

#[test]
fn test_копирай() {
    let оригинал = vec![1, 2, 3];
    let копие = копирай(&оригинал);
    assert_eq!(оригинал, копие);
}

#[test]
fn test_в_низ() {
    assert_eq!(в_низ(&5i32), "5");
    assert_eq!(в_низ(&3.14f64), "3.14");
    assert_eq!(в_низ(&true), "вярно");
    assert_eq!(в_низ(&false), "невярно");
    assert_eq!(в_низ(&"здравей".to_string()), "здравей");
}

#[test]
fn test_в_число() {
    assert_eq!(в_число("5").unwrap(), 5.0);
    assert_eq!(в_число("3.14").unwrap(), 3.14);
    assert!(в_число("невалидно").is_err());
}

#[test]
fn test_в_цяло() {
    assert_eq!(в_цяло("5").unwrap(), 5);
    assert_eq!(в_цяло("-10").unwrap(), -10);
    assert!(в_цяло("3.14").is_err());
}

#[test]
fn test_в_дробно() {
    assert_eq!(в_дробно("3.14").unwrap(), 3.14);
    assert_eq!(в_дробно("5").unwrap(), 5.0);
    assert!(в_дробно("невалидно").is_err());
}

#[test]
fn test_съвпадение() {
    assert!(съвпадение(&5i32, "цяло"));
    assert!(съвпадение(&"здравей".to_string(), "низ"));
    assert!(!съвпадение(&5i32, "низ"));
}

#[test]
fn test_съвпадение_с() {
    assert!(съвпадение_с(&5i32, &["цяло", "реално"]));
    assert!(!съвпадение_с(&5i32, &["низ", "булев"]));
}

