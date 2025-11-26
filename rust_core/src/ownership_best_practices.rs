//! Best Practices за Ownership и Borrowing в ЖАР Ядрото
//!
//! Този модул предоставя помощни функции и примери за правилно използване
//! на ownership и borrowing в ЖАР ядрото.

use crate::error::{ZharError, ZharResult};
#[allow(unused_imports)]
use std::collections::HashMap;

/// RAII wrapper за автоматично управление на ресурси
///
/// Гарантира, че ресурсите се освобождават автоматично при излизане от scope.
pub struct ResourceGuard<T> {
    value: Option<T>,
    cleanup: Option<Box<dyn FnOnce(&mut T)>>,
}

impl<T> ResourceGuard<T> {
    /// Създава нов ResourceGuard
    pub fn new(value: T) -> Self {
        Self {
            value: Some(value),
            cleanup: None,
        }
    }

    /// Добавя cleanup функция
    pub fn with_cleanup<F>(mut self, cleanup: F) -> Self
    where
        F: FnOnce(&mut T) + 'static,
    {
        self.cleanup = Some(Box::new(cleanup));
        self
    }

    /// Връща mutable reference към стойността
    pub fn get_mut(&mut self) -> &mut T {
        self.value.as_mut().expect("ResourceGuard value was taken")
    }

    /// Връща immutable reference към стойността
    pub fn get(&self) -> &T {
        self.value.as_ref().expect("ResourceGuard value was taken")
    }

    /// Взема ownership на стойността
    pub fn into_inner(mut self) -> T {
        // Disable cleanup преди да вземем стойността
        self.cleanup = None;
        // Вземаме стойността от Option
        self.value.take().expect("ResourceGuard value was already taken")
    }
}

impl<T> Drop for ResourceGuard<T> {
    fn drop(&mut self) {
        if let (Some(cleanup), Some(value)) = (self.cleanup.take(), self.value.as_mut()) {
            cleanup(value);
        }
    }
}

/// Smart pointer за shared ownership само когато е необходимо
///
/// Използва Arc само когато наистина е необходимо за shared ownership.
pub struct SharedValue<T> {
    inner: std::sync::Arc<T>,
}

impl<T> SharedValue<T> {
    /// Създава нов SharedValue
    pub fn new(value: T) -> Self {
        Self {
            inner: std::sync::Arc::new(value),
        }
    }

    /// Връща reference към стойността
    pub fn as_ref(&self) -> &T {
        &self.inner
    }

    /// Клонира Arc (само когато е необходимо)
    pub fn clone_arc(&self) -> std::sync::Arc<T> {
        std::sync::Arc::clone(&self.inner)
    }
}

impl<T> Clone for SharedValue<T> {
    fn clone(&self) -> Self {
        Self {
            inner: std::sync::Arc::clone(&self.inner),
        }
    }
}

/// Демонстрация на правилно използване на ownership
///
/// Показва как да се избегне ненужно използване на Arc/Rc.
pub fn demonstrate_ownership_best_practices() -> ZharResult<()> {
    // 1. Използване на owned стойности когато е възможно
    let value = String::from("Hello, ЖАР!");
    process_string(value);  // Ownership се предава
    
    // 2. Използване на borrowing когато не е нужен ownership
    let value2 = String::from("Hello, ЖАР!");
    process_string_ref(&value2);  // Borrowing - value2 все още е достъпен
    println!("{}", value2);  // Можем да използваме value2 отново
    
    // 3. Използване на Arc само когато е необходимо
    let shared = SharedValue::new(42i64);
    let shared2 = shared.clone();  // Arc clone - минимален overhead
    assert_eq!(*shared.as_ref(), *shared2.as_ref());
    
    // 4. Използване на RAII за автоматично управление
    let _guard = ResourceGuard::new(String::from("Resource"))
        .with_cleanup(|s| {
            println!("Cleaning up: {}", s);
        });
    // Resource се освобождава автоматично тук
    
    Ok(())
}

/// Обработва owned string
fn process_string(s: String) {
    println!("Processing: {}", s);
    // s се освобождава автоматично тук
}

/// Обработва string reference (borrowing)
fn process_string_ref(s: &str) {
    println!("Processing: {}", s);
    // s не се освобождава тук - ownership остава при извикващия
}

/// Демонстрация на правилно използване на Mutex
///
/// Показва как да се използва Mutex ефективно.
pub fn demonstrate_mutex_usage() -> ZharResult<()> {
    use std::sync::{Arc, Mutex};
    use std::thread;
    
    // Arc + Mutex само когато е необходимо за shared mutable state
    let data = Arc::new(Mutex::new(0i64));
    
    let mut handles = Vec::new();
    
    for _ in 0..4 {
        let data = Arc::clone(&data);
        let handle = thread::spawn(move || {
            let mut value = data.lock().unwrap();
            *value += 1;
        });
        handles.push(handle);
    }
    
    for handle in handles {
        handle.join().map_err(|e| {
            ZharError::concurrency(format!("Thread panicked: {:?}", e))
        })?;
    }
    
    let value = data.lock().unwrap();
    assert_eq!(*value, 4);
    
    Ok(())
}

/// Демонстрация на избегване на ненужни клонирания
///
/// Показва как да се избегне ненужно клониране на данни.
pub fn demonstrate_avoid_cloning() -> ZharResult<()> {
    let large_data = vec![0u8; 1000];
    
    // ЛОШО: Ненужно клониране
    // let cloned = large_data.clone();
    // process_data(cloned);
    
    // ДОБРЕ: Borrowing
    process_data(&large_data);
    
    // Можем да използваме large_data отново
    assert_eq!(large_data.len(), 1000);
    
    Ok(())
}

/// Обработва данни чрез borrowing
fn process_data(data: &[u8]) {
    println!("Processing {} bytes", data.len());
}

/// Демонстрация на правилно използване на lifetimes
///
/// Показва как да се използват lifetimes за предотвратяване на "висящи" указатели.
pub fn demonstrate_lifetime_usage<'a>(data: &'a [u8]) -> &'a [u8] {
    // Lifetime параметърът гарантира, че reference не надживява данните
    &data[..data.len().min(10)]
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_resource_guard() {
        let mut guard = ResourceGuard::new(String::from("Test"));
        guard.get_mut().push_str(" Resource");
        assert_eq!(guard.get(), "Test Resource");
        // String имплементира Clone, така че можем да използваме into_inner
        let value = guard.into_inner();
        assert_eq!(value, "Test Resource");
    }

    #[test]
    fn test_shared_value() {
        let shared = SharedValue::new(42i64);
        let shared2 = shared.clone();
        assert_eq!(*shared.as_ref(), *shared2.as_ref());
    }

    #[test]
    fn test_ownership_best_practices() {
        demonstrate_ownership_best_practices().unwrap();
    }

    #[test]
    fn test_mutex_usage() {
        demonstrate_mutex_usage().unwrap();
    }

    #[test]
    fn test_avoid_cloning() {
        demonstrate_avoid_cloning().unwrap();
    }

    #[test]
    fn test_lifetime_usage() {
        let data = vec![1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];
        let result = demonstrate_lifetime_usage(&data);
        assert_eq!(result.len(), 10);
    }
}

