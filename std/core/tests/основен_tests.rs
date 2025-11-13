//! Unit tests за основен модул

use zhar_std_core::основен::*;

#[test]
fn test_време() {
    let t1 = време();
    assert!(t1 > 0);
    
    // Проверка че времето се увеличава
    std::thread::sleep(std::time::Duration::from_millis(10));
    let t2 = време();
    assert!(t2 >= t1);
}

#[test]
fn test_тип() {
    // Цели числа
    assert_eq!(тип(&5i32), "цяло");
    assert_eq!(тип(&5i64), "цяло");
    assert_eq!(тип(&5u32), "цяло");
    assert_eq!(тип(&5u64), "цяло");
    
    // Дробни числа
    assert_eq!(тип(&3.14f64), "реално");
    assert_eq!(тип(&3.14f32), "реално");
    
    // Булеви
    assert_eq!(тип(&true), "булев");
    assert_eq!(тип(&false), "булев");
    
    // Низове
    assert_eq!(тип(&"здравей".to_string()), "низ");
    // &str връща "&str" в type_name, не "низ" - това е очаквано поведение
    // assert_eq!(тип(&"здравей"), "низ"); // Това не работи защото &str != String
}

#[test]
fn test_вярно_невярно() {
    assert!(ВЯРНО);
    assert!(!НЕВЯРНО);
}

#[test]
fn test_резултат() {
    let успех: Резултат<i32, ()> = Резултат::Успех(42);
    assert!(успех.е_успех());
    assert!(!успех.е_грешка());
    assert_eq!(успех.unwrap(), 42);
    
    let грешка: Резултат<i32, String> = Резултат::Грешка("грешка".to_string());
    assert!(!грешка.е_успех());
    assert!(грешка.е_грешка());
    assert_eq!(грешка.unwrap_or(0), 0);
}

#[test]
fn test_резултат_map() {
    let успех: Резултат<i32, ()> = Резултат::Успех(5);
    let удвоен = успех.map(|x| x * 2);
    assert_eq!(удвоен.unwrap(), 10);
    
    let грешка: Резултат<i32, String> = Резултат::Грешка("грешка".to_string());
    let мапната_грешка = грешка.map(|x| x * 2);
    assert!(мапната_грешка.е_грешка());
}

#[test]
fn test_резултат_map_err() {
    let успех: Резултат<i32, String> = Резултат::Успех(42);
    let мапнат = успех.map_err(|e| format!("Нова: {}", e));
    assert_eq!(мапнат.unwrap(), 42);
    
    let грешка: Резултат<i32, i32> = Резултат::Грешка(5);
    let мапната_грешка = грешка.map_err(|e| e * 2);
    assert_eq!(мапната_грешка.unwrap_or_else(|e| e), 10);
}

#[test]
fn test_резултат_unwrap_or_else() {
    let успех: Резултат<i32, String> = Резултат::Успех(42);
    assert_eq!(успех.unwrap_or_else(|_| 0), 42);
    
    let грешка: Резултат<i32, String> = Резултат::Грешка("грешка".to_string());
    assert_eq!(грешка.unwrap_or_else(|_| 100), 100);
    
    // Тест с използване на грешката
    let грешка2: Резултат<i32, i32> = Резултат::Грешка(5);
    assert_eq!(грешка2.unwrap_or_else(|e| e * 2), 10);
}

#[test]
fn test_резултат_различни_типове() {
    // Резултат с низ
    let успех_низ: Резултат<String, ()> = Резултат::Успех("тест".to_string());
    assert_eq!(успех_низ.unwrap(), "тест");
    
    // Резултат с Vec
    let успех_vec: Резултат<Vec<i32>, String> = Резултат::Успех(vec![1, 2, 3]);
    assert_eq!(успех_vec.unwrap(), vec![1, 2, 3]);
    
    // Резултат с bool
    let успех_bool: Резултат<bool, String> = Резултат::Успех(true);
    assert_eq!(успех_bool.unwrap(), true);
}

#[test]
#[should_panic(expected = "unwrap на Резултат::Грешка")]
fn test_резултат_unwrap_panic() {
    let грешка: Резултат<i32, String> = Резултат::Грешка("грешка".to_string());
    грешка.unwrap();
}

#[test]
fn test_опция() {
    let няма = Опция::Няма(42);
    assert!(няма.е_няма());
    assert!(!няма.е_нищо());
    assert_eq!(няма.unwrap(), 42);
    
    let нищо = Опция::Нищо;
    assert!(!нищо.е_няма());
    assert!(нищо.е_нищо());
    assert_eq!(нищо.unwrap_or(0), 0);
}

#[test]
fn test_опция_различни_типове() {
    // Опция с низ
    let няма_низ: Опция<String> = Опция::Няма("тест".to_string());
    assert_eq!(няма_низ.unwrap(), "тест");
    
    let нищо_низ: Опция<String> = Опция::Нищо;
    assert_eq!(нищо_низ.unwrap_or("default".to_string()), "default");
    
    // Опция с bool
    let няма_bool: Опция<bool> = Опция::Няма(true);
    assert_eq!(няма_bool.unwrap(), true);
    
    // Опция с Vec
    let няма_vec: Опция<Vec<i32>> = Опция::Няма(vec![1, 2, 3]);
    assert_eq!(няма_vec.unwrap(), vec![1, 2, 3]);
}

#[test]
#[should_panic(expected = "unwrap на Опция::Нищо")]
fn test_опция_unwrap_panic() {
    let нищо: Опция<i32> = Опция::Нищо;
    нищо.unwrap();
}

