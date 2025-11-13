//! Ownership и Borrowing Гаранции в ЖАР Ядрото
//!
//! Този модул документира и демонстрира как Rust ownership системата
//! гарантира безопасност и производителност в ЖАР ядрото.

use crate::types::ZharValue;
use crate::error::{ZharError, ZharResult};
use std::collections::HashMap;

/// Демонстрация на Ownership системата
///
/// Показва как ownership се предава без копиране.
pub fn demonstrate_ownership() -> ZharResult<ZharValue> {
    // Създаване на owned стойност
    let value = ZharValue::Integer(42);
    
    // Ownership се предава, не се копира
    let result = process_owned_value(value);
    
    // value вече не е достъпен тук (ownership е предаден)
    // Това е compile-time проверка - кодът няма да се компилира ако опитаме да използваме value
    
    Ok(result)
}

/// Обработва owned стойност
///
/// Ownership се предава на функцията, която става собственик.
fn process_owned_value(value: ZharValue) -> ZharValue {
    // value е owned тук
    // Можем да го модифицираме или да го върнем
    match value {
        ZharValue::Integer(n) => ZharValue::Integer(n * 2),
        _ => value,
    }
    // value се освобождава автоматично при излизане от scope
}

/// Демонстрация на Borrowing (заем)
///
/// Показва как immutable и mutable borrowing работи.
pub fn demonstrate_borrowing() -> ZharResult<i64> {
    let mut value = 42i64;
    
    // Immutable borrow - може да има множество едновременно
    let ref1 = &value;
    let ref2 = &value;
    
    // Можем да използваме и двата reference едновременно
    let sum = *ref1 + *ref2;
    
    // ref1 и ref2 излизат от scope тук
    
    // Сега можем да направим mutable borrow
    let ref_mut = &mut value;
    *ref_mut += 10;
    
    Ok(value)
}

/// Демонстрация на Thread Safety
///
/// Показва как Rust гарантира thread safety чрез ownership.
pub fn demonstrate_thread_safety() -> ZharResult<()> {
    use std::sync::{Arc, Mutex};
    use std::thread;
    
    // Arc - Atomic Reference Counting за shared ownership
    // Mutex - за thread-safe mutable access
    let shared_data = Arc::new(Mutex::new(HashMap::<String, u64>::new()));
    
    let mut handles = Vec::new();
    
    // Създаване на множество нишки
    for i in 0..4 {
        let data = Arc::clone(&shared_data);
        
        let handle = thread::spawn(move || {
            // Всяка нишка има Arc clone - shared ownership
            let mut map = data.lock().unwrap();
            map.insert(format!("thread_{}", i), i as u64);
        });
        
        handles.push(handle);
    }
    
    // Изчакване на всички нишки
    for handle in handles {
        handle.join().map_err(|e| {
            ZharError::concurrency(format!("Thread panicked: {:?}", e))
        })?;
    }
    
    // Проверка на резултата
    let map = shared_data.lock().unwrap();
    assert_eq!(map.len(), 4);
    
    Ok(())
}

/// Демонстрация на Lifetime гаранции
///
/// Показва как lifetime системата предотвратява "висящи" указатели.
pub fn demonstrate_lifetimes() -> ZharResult<()> {
    let value = String::from("Hello, ЖАР!");
    
    // Reference с lifetime - гарантира, че reference не надживява данните
    let reference = get_reference(&value);
    
    // Можем да използваме reference докато value е в scope
    assert_eq!(reference, "Hello, ЖАР!");
    
    // value се освобождава тук, но reference вече не е достъпен
    // Lifetime системата гарантира това на compile-time
    
    Ok(())
}

/// Връща reference с lifetime
///
/// Lifetime параметърът гарантира, че reference не надживява данните.
fn get_reference<'a>(s: &'a str) -> &'a str {
    s
}

/// Демонстрация на Zero-Cost Abstractions
///
/// Показва как ownership проверките нямат runtime overhead.
pub fn demonstrate_zero_cost() -> ZharResult<Vec<i64>> {
    let mut vec = Vec::new();
    
    // Ownership се предава без копиране
    for i in 0..1000 {
        vec.push(i);
    }
    
    // Ownership се предава на функцията
    let result = process_vector(vec);
    
    // vec вече не е достъпен тук
    // Компилаторът оптимизира това до минимален overhead
    
    Ok(result)
}

/// Обработва вектор
///
/// Ownership се предава, не се копира.
fn process_vector(mut vec: Vec<i64>) -> Vec<i64> {
    vec.push(42);
    vec
}

/// Демонстрация на Memory Safety
///
/// Показва как Rust предотвратява common memory errors.
pub fn demonstrate_memory_safety() -> ZharResult<()> {
    // 1. Use-after-free - НЕВЪЗМОЖНО
    // Rust гарантира, че данните са винаги валидни
    
    // 2. Double-free - НЕВЪЗМОЖНО
    // Ownership системата гарантира, че данните се освобождават само веднъж
    
    // 3. Memory leaks - МИНИМИЗИРАНИ
    // Ownership системата автоматично освобождава памет
    // Arc/Rc могат да създадат цикли, но това е рядко
    
    // 4. Buffer overflow - ПРЕДОТВРАТЕНО
    // Rust проверява bounds на compile-time и runtime
    
    let vec = vec![1, 2, 3, 4, 5];
    
    // Безопасен достъп - Option се връща
    match vec.get(10) {
        Some(_) => unreachable!(),
        None => {
            // Безопасно - няма crash
        }
    }
    
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_ownership() {
        let result = demonstrate_ownership().unwrap();
        assert!(matches!(result, ZharValue::Integer(84)));
    }

    #[test]
    fn test_borrowing() {
        let result = demonstrate_borrowing().unwrap();
        assert_eq!(result, 52);
    }

    #[test]
    fn test_thread_safety() {
        demonstrate_thread_safety().unwrap();
    }

    #[test]
    fn test_lifetimes() {
        demonstrate_lifetimes().unwrap();
    }

    #[test]
    fn test_zero_cost() {
        let result = demonstrate_zero_cost().unwrap();
        assert_eq!(result.len(), 1001);
        assert_eq!(result[1000], 42);
    }

    #[test]
    fn test_memory_safety() {
        demonstrate_memory_safety().unwrap();
    }
}

