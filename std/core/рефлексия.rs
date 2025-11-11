//! Рефлексия и компилаторно API
//!
//! Стабилен API v1.0.0

use std::any::TypeId;

/// Връща типа на стойността като низ
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(тип(5))  // → "цяло"
/// печат(тип("здравей"))  // → "низ"
/// ```
pub fn тип<T>(_value: &T) -> &'static str {
    let type_name = std::any::type_name::<T>();
    
    // Мапиране на стандартни Rust типове към български
    match type_name {
        "i8" | "i16" | "i32" | "i64" | "isize" | "u8" | "u16" | "u32" | "u64" | "usize" => "цяло",
        "f32" | "f64" => "реално",
        "bool" => "булев",
        "str" | "alloc::string::String" | "std::string::String" => "низ",
        "()" | "core::option::Option<alloc::boxed::Box<dyn core::any::Any>>" => "нищо",
        _ => {
            // Опитваме се да извлечем име от type_name
            if let Some(last_part) = type_name.split("::").last() {
                last_part
            } else {
                type_name
            }
        }
    }
}

/// Връща името на функция като низ
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(функция_име(печат))  // → "печат"
/// ```
pub fn функция_име<F>(_func: F) -> &'static str
where
    F: 'static,
{
    let type_name = std::any::type_name::<F>();
    
    // Извличане на име на функция от type signature
    // Например: "fn() -> ()" или "for<'r> fn(&'r str) -> ()"
    if let Some(name_start) = type_name.find("fn(") {
        // Търсим име преди "fn("
        let before_fn = &type_name[..name_start];
        if let Some(last_part) = before_fn.split("::").last() {
            if !last_part.is_empty() {
                return last_part;
            }
        }
    }
    
    // Fallback - опитваме се да извлечем последната част
    if let Some(last_part) = type_name.split("::").last() {
        last_part
    } else {
        type_name
    }
}

/// Връща списък с имена на наличните модули
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(модули())  // → ["core", "io", "math", "net", "text", "crypto", "data", "system", "async", "json", "fs", "ai"]
/// ```
pub fn модули() -> Vec<&'static str> {
    vec![
        "core",
        "io",
        "math",
        "net",
        "text",
        "crypto",
        "data",
        "system",
        "async",
        "json",
        "fs",
        "ai",
    ]
}

/// Връща информация за тип
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека инфо = тип_инфо(5)
/// печат(инфо.име)  // "цяло"
/// печат(инфо.размер)  // 8
/// ```
#[derive(Debug, Clone)]
pub struct ТипИнфо {
    pub име: String,
    pub размер: usize,
    pub тип_id: String,
}

pub fn тип_инфо<T>(_value: &T) -> ТипИнфо
where
    T: 'static,
{
    ТипИнфо {
        име: тип(_value).to_string(),
        размер: std::mem::size_of::<T>(),
        тип_id: format!("{:?}", TypeId::of::<T>()),
    }
}

/// Връща списък с функции в модул
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(функции_в_модул("core"))  // → ["време", "тип", "ВЯРНО", "НЕВЯРНО"]
/// ```
pub fn функции_в_модул(module_name: &str) -> Vec<&'static str> {
    match module_name {
        "core" => vec!["време", "тип", "ВЯРНО", "НЕВЯРНО", "функция_име", "модули", "тип_инфо"],
        "io" => vec!["прочети_файл", "запиши_файл", "вход", "изход"],
        "math" => vec!["sqrt", "pow", "round", "ПИ", "Е"],
        "text" => vec!["дължина", "замени", "съвпадение", "раздели", "обединение"],
        "data" => vec!["филтрирай", "мап", "редуцирай", "подреди", "уникални"],
        "crypto" => vec!["md5", "sha256", "bcrypt", "encode", "decode", "sign", "verify"],
        "net" => vec!["http_get", "http_post", "socket", "dns_resolve"],
        "system" => vec!["env", "os", "exec", "памет", "cpu", "време"],
        "ai" => vec!["зареди_модел", "предскажи", "анализирай_текст"],
        "json" => vec!["чети", "пиши", "toml_чети"],
        _ => vec![],
    }
}

/// Връща списък с типове в модул
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(типове_в_модул("core"))  // → ["Точка", "Резултат", "Опция", "Вектор", "Множество", "Канал"]
/// ```
pub fn типове_в_модул(module_name: &str) -> Vec<&'static str> {
    match module_name {
        "core" => vec!["Точка", "Резултат", "Опция", "Вектор", "Множество", "Канал"],
        "math" => vec!["Вектор", "Матрица"],
        "data" => vec!["Речник", "Вектор", "Множество"],
        "async" => vec!["Канал", "Изпращач", "Получател"],
        _ => vec![],
    }
}

/// Връща версия на модул
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(версия_модул("core"))  // → "1.0.0"
/// ```
pub fn версия_модул(module_name: &str) -> &'static str {
    match module_name {
        "core" | "io" | "math" | "net" | "text" | "crypto" | "data" | "system" | "async" | "json" | "fs" | "ai" => "1.0.0",
        _ => "неизвестна",
    }
}

/// Проверява дали модул съществува
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// ако модул_съществува("core") {
///     печат("Модулът core съществува")
/// }
/// ```
pub fn модул_съществува(module_name: &str) -> bool {
    модули().contains(&module_name)
}

