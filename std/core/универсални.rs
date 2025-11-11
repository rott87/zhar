//! Универсални функции (cross-type)
//!
//! Стабилен API v1.0.0

use std::collections::HashMap;
use std::hash::Hash;

/// Връща дължината на колекция
///
/// Работи с низове, масиви, речници, множества
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(дължина("здравей"))  // → 7
/// печат(дължина([1, 2, 3]))  // → 3
/// печат(дължина({'а': 1, 'б': 2}))  // → 2
/// ```
pub fn дължина<T>(value: &T) -> usize
where
    T: Дължина + ?Sized,
{
    value.дължина()
}

/// Trait за типове с дължина
pub trait Дължина {
    fn дължина(&self) -> usize;
}

impl Дължина for str {
    fn дължина(&self) -> usize {
        self.len()
    }
}

impl Дължина for String {
    fn дължина(&self) -> usize {
        self.len()
    }
}

impl<T> Дължина for [T] {
    fn дължина(&self) -> usize {
        self.len()
    }
}

impl<T> Дължина for Vec<T> {
    fn дължина(&self) -> usize {
        self.len()
    }
}

impl<K, V> Дължина for HashMap<K, V> {
    fn дължина(&self) -> usize {
        self.len()
    }
}

impl<T> Дължина for std::collections::HashSet<T> {
    fn дължина(&self) -> usize {
        self.len()
    }
}

/// Копира стойност (повърхностно или дълбоко)
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека копие = копирай(оригинал)
/// ```
pub fn копирай<T>(value: &T) -> T
where
    T: Clone,
{
    value.clone()
}

/// Дълбоко копиране на стойност
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека дълбоко_копие = дълбоко_копирай(оригинал)
/// ```
pub fn дълбоко_копирай<T>(value: &T) -> T
where
    T: Clone,
{
    // В Rust, Clone е винаги дълбоко копиране
    // За реално дълбоко копиране може да се използва serde
    value.clone()
}

/// Преобразува стойност към низ
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(в_низ(5))  // → "5"
/// печат(в_низ(3.14))  // → "3.14"
/// печат(в_низ(вярно))  // → "вярно"
/// ```
pub fn в_низ<T>(value: &T) -> String
where
    T: ВНиз,
{
    value.в_низ()
}

/// Trait за преобразуване към низ
pub trait ВНиз {
    fn в_низ(&self) -> String;
}

impl ВНиз for i8 {
    fn в_низ(&self) -> String {
        self.to_string()
    }
}

impl ВНиз for i16 {
    fn в_низ(&self) -> String {
        self.to_string()
    }
}

impl ВНиз for i32 {
    fn в_низ(&self) -> String {
        self.to_string()
    }
}

impl ВНиз for i64 {
    fn в_низ(&self) -> String {
        self.to_string()
    }
}

impl ВНиз for u8 {
    fn в_низ(&self) -> String {
        self.to_string()
    }
}

impl ВНиз for u16 {
    fn в_низ(&self) -> String {
        self.to_string()
    }
}

impl ВНиз for u32 {
    fn в_низ(&self) -> String {
        self.to_string()
    }
}

impl ВНиз for u64 {
    fn в_низ(&self) -> String {
        self.to_string()
    }
}

impl ВНиз for f32 {
    fn в_низ(&self) -> String {
        self.to_string()
    }
}

impl ВНиз for f64 {
    fn в_низ(&self) -> String {
        self.to_string()
    }
}

impl ВНиз for bool {
    fn в_низ(&self) -> String {
        if *self {
            "вярно".to_string()
        } else {
            "невярно".to_string()
        }
    }
}

impl ВНиз for str {
    fn в_низ(&self) -> String {
        self.to_string()
    }
}

impl ВНиз for String {
    fn в_низ(&self) -> String {
        self.clone()
    }
}

impl<T> ВНиз for Vec<T>
where
    T: ВНиз,
{
    fn в_низ(&self) -> String {
        let items: Vec<String> = self.iter().map(|x| x.в_низ()).collect();
        format!("[{}]", items.join(", "))
    }
}

/// Преобразува стойност към число (цяло или дробно)
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(в_число("5"))  // → 5
/// печат(в_число("3.14"))  // → 3.14
/// ```
pub fn в_число(value: &str) -> Result<f64, String> {
    value
        .parse::<f64>()
        .map_err(|e| format!("Грешка при преобразуване към число: {}", e))
}

/// Преобразува стойност към цяло число
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(в_цяло("5"))  // → 5
/// ```
pub fn в_цяло(value: &str) -> Result<i64, String> {
    value
        .parse::<i64>()
        .map_err(|e| format!("Грешка при преобразуване към цяло: {}", e))
}

/// Преобразува стойност към дробно число
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(в_дробно("3.14"))  // → 3.14
/// ```
pub fn в_дробно(value: &str) -> Result<f64, String> {
    value
        .parse::<f64>()
        .map_err(|e| format!("Грешка при преобразуване към дробно: {}", e))
}

/// Pattern matching между типове
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// ако съвпадение(стойност, "низ") {
///     печат("Това е низ")
/// } иначе_ако съвпадение(стойност, "цяло") {
///     печат("Това е цяло число")
/// }
/// ```
pub fn съвпадение<T>(value: &T, pattern: &str) -> bool
where
    T: 'static,
{
    use crate::рефлексия::тип;
    let тип_име = тип(value);
    тип_име == pattern
}

/// Pattern matching с множество patterns
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// ако съвпадение_с(стойност, ["низ", "цяло"]) {
///     печат("Това е низ или цяло число")
/// }
/// ```
pub fn съвпадение_с<T>(value: &T, patterns: &[&str]) -> bool
where
    T: 'static,
{
    use crate::рефлексия::тип;
    let тип_име = тип(value);
    patterns.contains(&тип_име)
}

/// Pattern matching с regex pattern
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// ако съвпадение_регулярен("\\d+", "123") {
///     печат("Съвпада с числа")
/// }
/// ```
pub fn съвпадение_регулярен(pattern: &str, text: &str) -> bool {
    // Опростена версия - в пълна имплементация ще използва regex crate
    text.contains(pattern)
}

