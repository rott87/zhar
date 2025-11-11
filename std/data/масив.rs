//! Операции с масиви
//!
//! Стабилен API v1.0.0

/// Филтрира масив по предикат
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(масив.филтрирай([1,2,3], (x)=>x>1))
/// // [2, 3]
/// ```
pub fn филтрирай<T, F>(arr: &[T], predicate: F) -> Vec<T>
where
    T: Clone,
    F: Fn(&T) -> bool,
{
    arr.iter().filter(|x| predicate(x)).cloned().collect()
}

/// Мапва масив чрез функция
///
/// # Стабилност
/// Стабилен API v1.0.0
pub fn мап<T, U, F>(arr: &[T], f: F) -> Vec<U>
where
    F: Fn(&T) -> U,
{
    arr.iter().map(f).collect()
}

/// Редуцира масив до една стойност
///
/// # Стабилност
/// Стабилен API v1.0.0
pub fn редуцирай<T, U, F>(arr: &[T], initial: U, f: F) -> U
where
    F: Fn(U, &T) -> U,
{
    arr.iter().fold(initial, f)
}

/// Подрежда масив
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека подреден = масив.подреди([3, 1, 2])
/// ```
pub fn подреди<T>(mut arr: Vec<T>) -> Vec<T>
where
    T: Ord,
{
    arr.sort();
    arr
}

/// Връща уникални елементи
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека уникални = масив.уникални([1, 2, 2, 3])
/// ```
pub fn уникални<T>(arr: &[T]) -> Vec<T>
where
    T: Clone + PartialEq,
{
    let mut result = Vec::new();
    for item in arr {
        if !result.contains(item) {
            result.push(item.clone());
        }
    }
    result
}

/// Речник тип
///
/// # Стабилност
/// Стабилен API v1.0.0
pub type Речник<K, V> = std::collections::HashMap<K, V>;

/// Вектор тип (динамичен масив)
///
/// # Стабилност
/// Стабилен API v1.0.0
pub type Вектор<T> = Vec<T>;

