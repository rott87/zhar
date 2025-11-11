//! Unit tests за рефлексия модул

use zhar_std_core::рефлексия::*;

#[test]
fn test_тип() {
    assert_eq!(тип(&5i32), "цяло");
    assert_eq!(тип(&3.14f64), "реално");
    assert_eq!(тип(&true), "булев");
    assert_eq!(тип(&"здравей".to_string()), "низ");
}

#[test]
fn test_модули() {
    let модули = модули();
    assert!(модули.contains(&"core"));
    assert!(модули.contains(&"io"));
    assert!(модули.contains(&"math"));
    assert!(модули.len() > 0);
}

#[test]
fn test_тип_инфо() {
    let инфо = тип_инфо(&5i32);
    assert_eq!(инфо.име, "цяло");
    assert!(инфо.размер > 0);
    assert!(!инфо.тип_id.is_empty());
}

#[test]
fn test_функции_в_модул() {
    let функции = функции_в_модул("core");
    assert!(функции.contains(&"време"));
    assert!(функции.contains(&"тип"));
    assert!(функции.len() > 0);
}

#[test]
fn test_типове_в_модул() {
    let типове = типове_в_модул("core");
    assert!(типове.contains(&"Точка"));
    assert!(типове.contains(&"Резултат"));
    assert!(типове.len() > 0);
}

#[test]
fn test_версия_модул() {
    assert_eq!(версия_модул("core"), "1.0.0");
    assert_eq!(версия_модул("io"), "1.0.0");
    assert_eq!(версия_модул("несъществуващ"), "неизвестна");
}

#[test]
fn test_модул_съществува() {
    assert!(модул_съществува("core"));
    assert!(модул_съществува("io"));
    assert!(!модул_съществува("несъществуващ"));
}

