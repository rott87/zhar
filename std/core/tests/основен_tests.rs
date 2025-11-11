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
    assert_eq!(тип(&5i32), "цяло");
    assert_eq!(тип(&3.14f64), "реално");
    assert_eq!(тип(&true), "булев");
    assert_eq!(тип(&"здравей".to_string()), "низ");
}

#[test]
fn test_ВЯРНО_НЕВЯРНО() {
    assert_eq!(ВЯРНО, true);
    assert_eq!(НЕВЯРНО, false);
}

#[test]
fn test_Резултат() {
    let успех = Резултат::Успех(42);
    assert_eq!(успех.unwrap(), 42);
    
    let грешка = Резултат::Грешка("грешка".to_string());
    assert_eq!(грешка.unwrap_or(0), 0);
}

#[test]
fn test_Опция() {
    let няма = Опция::Няма(42);
    assert!(няма.е_няма());
    assert!(!няма.е_нищо());
    assert_eq!(няма.unwrap(), 42);
    
    let нищо = Опция::Нищо;
    assert!(!нищо.е_няма());
    assert!(нищо.е_нищо());
    assert_eq!(нищо.unwrap_or(0), 0);
}

