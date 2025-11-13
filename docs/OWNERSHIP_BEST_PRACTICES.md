# ЖАР - Ownership Best Practices

## 🎯 Преглед

Този документ описва best practices за използване на ownership и borrowing в ЖАР ядрото.

## 📋 Основни Принципи

### 1. Използване на owned стойности когато е възможно

**ДОБРЕ:**
```rust
fn process_string(s: String) {
    // Ownership се предава - няма клониране
    println!("{}", s);
}
```

**ЛОШО:**
```rust
fn process_string_bad(s: String) {
    let cloned = s.clone();  // Ненужно клониране
    println!("{}", cloned);
}
```

### 2. Използване на borrowing когато не е нужен ownership

**ДОБРЕ:**
```rust
fn process_string_ref(s: &str) {
    // Borrowing - няма ownership transfer
    println!("{}", s);
}

let value = String::from("Hello");
process_string_ref(&value);  // value все още е достъпен
println!("{}", value);  // OK
```

**ЛОШО:**
```rust
fn process_string_bad(s: String) {
    // Ownership се предава - value вече не е достъпен
    println!("{}", s);
}

let value = String::from("Hello");
process_string_bad(value);  // value се move-ва
println!("{}", value);  // ERROR: value вече не е достъпен
```

### 3. Използване на Arc/Rc само когато е необходимо

**ДОБРЕ:**
```rust
// Arc само когато е необходимо за shared ownership
let shared = Arc::new(Mutex::new(data));

// Borrowing когато е възможно
fn process_data(data: &Data) {
    // ...
}
```

**ЛОШО:**
```rust
// Arc за данни, които не се споделят
let unnecessary = Arc::new(data);  // Ненужно overhead

// Arc когато borrowing е достатъчно
fn process_data_bad(data: Arc<Data>) {
    // ...
}
```

### 4. Използване на RAII за автоматично управление

**ДОБРЕ:**
```rust
let guard = ResourceGuard::new(resource)
    .with_cleanup(|r| cleanup(r));
// Resource се освобождава автоматично при излизане от scope
```

**ЛОШО:**
```rust
let resource = create_resource();
// ... код ...
cleanup(&mut resource);  // Лесно да се забрави
```

## 🔧 Практически Примери

### Пример 1: Обработка на данни

```rust
// ДОБРЕ: Borrowing
fn process_large_data(data: &[u8]) {
    // Няма клониране на големи данни
    for byte in data {
        // обработка
    }
}

// ЛОШО: Ownership transfer
fn process_large_data_bad(data: Vec<u8>) {
    // Данните се клонират или move-ват
    for byte in data {
        // обработка
    }
}
```

### Пример 2: Thread safety

```rust
// ДОБРЕ: Arc + Mutex само когато е необходимо
let shared = Arc::new(Mutex::new(data));
let shared2 = Arc::clone(&shared);  // Minimal overhead

// ЛОШО: Ненужен Arc
let unnecessary = Arc::new(data);  // Ненужно за single-threaded код
```

### Пример 3: Resource management

```rust
// ДОБРЕ: RAII
let guard = ResourceGuard::new(file)
    .with_cleanup(|f| f.close());
// File се затваря автоматично

// ЛОШО: Manual управление
let file = open_file();
// ... код ...
file.close();  // Лесно да се забрави
```

## 📊 Сравнение: Overhead

| Подход | Overhead | Кога да се използва |
|--------|----------|---------------------|
| Owned | Нулев | Когато ownership е необходим |
| Borrowing | Нулев | Когато ownership не е необходим |
| Arc | Минимален | Когато е необходим shared ownership |
| Rc | Минимален | Когато е необходим shared ownership (single-threaded) |
| Clone | Висок | Само когато е абсолютно необходимо |

## 🔧 Инструменти за Анализ

### Ownership Analyzer

ЖАР предоставя `OwnershipAnalyzer` за анализ на ownership използването:

```rust
use zhar_core::ownership_analyzer::OwnershipAnalyzer;

let mut analyzer = OwnershipAnalyzer::new();
let stats = analyzer.analyze()?;

println!("Owned values: {}", stats.owned_values);
println!("Borrowed values: {}", stats.borrowed_values);
println!("Arc usage: {}", stats.arc_usage);

// Получаване на препоръки
for recommendation in analyzer.get_recommendations() {
    println!("{}", recommendation);
}
```

### Проверка на Оптималност

```rust
use zhar_core::ownership_analyzer::check_ownership_optimality;

let is_optimal = check_ownership_optimality()?;
if !is_optimal {
    println!("Ownership използването може да се подобри");
}
```

## 🎯 Заключение

Следването на тези best practices гарантира:

1. **Минимален overhead** - използване на най-ефективния подход
2. **Безопасност** - правилно управление на ресурси
3. **Читаемост** - ясен код с ясни ownership семантики

**ЖАР е проектиран за производителност и безопасност!**

## 🔗 Свързани документи

- [RUST_OWNERSHIP_GUARANTEES.md](RUST_OWNERSHIP_GUARANTEES.md) - Ownership гаранции
- [ownership_analyzer.rs](../rust_core/src/ownership_analyzer.rs) - Ownership анализатор

