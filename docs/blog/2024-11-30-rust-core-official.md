# Защо Rust Core е официалното ядро на ЖАР

*30 ноември 2024*

След внимателен анализ и месеци разработка, взехме решението да обявим **Rust Core** като официалното production ядро на ЖАР. В тази статия обясняваме защо и какво означава това за потребителите.

## 🎯 Критериите за избор

При избора на официално ядро, разгледахме следните критерии:

| Критерий | Python | Rust | C++ | Go |
|----------|--------|------|-----|-----|
| Производителност | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Memory Safety | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| Зрялост | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| Поддръжка | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| Unicode | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |

## 🦀 Защо Rust?

### 1. Memory Safety без Garbage Collector

Rust гарантира memory safety по време на компилация:

```rust
// Ownership system предотвратява use-after-free
fn process_data(data: String) {
    // data е owned тук
    println!("{}", data);
} // data се освобождава автоматично

// Borrow checker предотвратява data races
fn parallel_access(data: &[i64]) {
    data.par_iter().for_each(|x| println!("{}", x));
}
```

За език като ЖАР, който е насочен и към обучение, това означава:
- По-малко криптични грешки
- По-предвидимо поведение
- По-лесно debugging

### 2. Производителност

Нашите бенчмаркове показват:

```
Benchmark: Fibonacci(40)
Python Core:  45.2s
Rust Core:    0.8s
Speedup:      56x

Benchmark: String processing (1M chars)
Python Core:  2.1s
Rust Core:    0.15s
Speedup:      14x

Benchmark: List operations (100K items)
Python Core:  0.9s
Rust Core:    0.05s
Speedup:      18x
```

### 3. Unicode поддръжка

Rust има native UTF-8 низове и отлична Unicode поддръжка:

```rust
// UAX #31 идентификатори
use unicode_ident::{is_xid_start, is_xid_continue};

// NFC нормализация
use unicode_normalization::UnicodeNormalization;

// UTS #39 confusable detection
let is_safe = check_identifier_security("променлива", strict: true);
```

Това е критично за ЖАР, който използва кирилица.

### 4. FFI възможности

Rust позволява лесна интеграция с Python (PyO3), C (FFI) и WebAssembly:

```rust
#[pyfunction]
fn zhar_parse(source: &str) -> PyResult<PyObject> {
    let ast = parse(source)?;
    Python::with_gil(|py| ast.into_py(py))
}
```

## 📊 Runtime Policy

С това решение, въвеждаме официалната Runtime Policy:

| Ядро | Статус | CI Policy |
|------|--------|-----------|
| **Rust Core** | 🟢 Production | Червено = Блокиращо |
| Python Core | 🔵 Reference | Жълто допустимо |
| C++ Core | 🟠 Experimental | Allow-fail |
| Go Core | 🟠 Experimental | Allow-fail |

## 🔄 Какво означава това за потребителите?

### За нови проекти

Използвайте Rust Core по подразбиране:

```bash
# Инсталация с Rust runtime
zharup install --runtime=rust

# Или изрично
zhar --runtime=rust script.zhar
```

### За съществуващи проекти

Python Core продължава да работи като референтна имплементация. Няма breaking changes.

### За contributors

- Нови функции се имплементират първо в Rust Core
- Python Core се поддържа в sync за валидация
- C++/Go са за експериментиране

## 🚀 Какво следва?

1. **AOT компилация** - Native executables
2. **WebAssembly** - ЖАР в браузъра
3. **SIMD оптимизации** - Още по-бързо
4. **Async runtime** - Конкурентност

## 📚 Ресурси

- [Rust Core документация](/docs/cores/rust.md)
- [Runtime Policy](/docs/RUNTIME_POLICY.md)
- [Migration Guide](/docs/guides/migration-to-rust.md)

---

*Въпроси? Присъединете се към [Discord](https://discord.gg/zhar-lang)!*

**Тагове:** #rust #core #announcement

