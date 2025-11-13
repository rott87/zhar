# Адресирани грешки и решения

## E0432/E0433/E0412/E0425: Unresolved import/undeclared модули

### Проблем
Бенчовете използват private API (`AdvancedSIMD`, `BulgarianKeywords`, `WorkStealingScheduler`, `AdvancedMemoryManager`), което води до unresolved import грешки когато тези модули не са достъпни или не са компилирани.

### Решение
1. **Извадени бенчовете от default билд:**
   ```toml
   [features]
   benchmarks = []  # бенчовете няма да се билдват по подразбиране
   ```

2. **Изолирани с `[[bench]]` секции:**
   ```toml
   [[bench]]
   name = "hot_paths_bench"
   harness = false
   required-features = ["benchmarks"]
   ```

3. **Стабилизиран `hot_paths_bench.rs`:**
   - Използва само стандартни Rust типове
   - Не зависи от private API
   - Самодостатъчен бенч

### Резултат
- `cargo check` и `cargo test` не се чупят от бенчове
- Бенчовете се билдват само с `--features benchmarks`
- Private API остава изолиран

---

## E0599: Неправилна употреба на iterator API

### Проблем
Грешно използване на `.iter(closure)` вместо правилния iterator chain.

### Решение
Използваме правилния iterator API:
```rust
// ✅ ПРАВИЛНО
fn dot_naive(a: &[f64], rhs: &[f64]) -> f64 {
    a.iter().zip(rhs.iter()).map(|(x, y)| x * y).sum::<f64>()
}

// ❌ ГРЕШНО (не съществува)
a.iter(|x| x)  // .iter() не приема closure
```

### Правилни методи:
- `.iter()` - създава iterator
- `.zip()` - комбинира два итератора
- `.map()` - трансформира елементите
- `.sum()` - сумира резултатите
- `.collect()` - събира в колекция

### Резултат
- Кодът компилира без E0599 грешки
- Използва стандартни Rust iterator методи

---

## E0277: Липсва trait в обхвата

### Проблем
Използване на методи като `.collect_vec()`, които изискват trait импорт.

### Решение
Ако има `.collect_vec()` в кода:

1. **Добави зависимост:**
   ```toml
   [dependencies]
   itertools = "0.12"
   ```

2. **Импортирай trait:**
   ```rust
   use itertools::Itertools;
   
   let vec: Vec<_> = iterator.collect_vec();
   ```

### Алтернатива
Използвай стандартния `.collect()`:
```rust
let vec: Vec<_> = iterator.collect();
```

### Статус
- В момента няма `.collect_vec()` в кода
- Не е необходимо да се добавя `itertools`

---

## Обобщение

| Грешка | Проблем | Решение | Статус |
|--------|---------|---------|--------|
| E0432/E0433/E0412/E0425 | Unresolved import от private API | Изолирани бенчове с `benchmarks` feature | ✅ Решено |
| E0599 | Неправилна употреба на `.iter(closure)` | Използване на правилния iterator API | ✅ Решено |
| E0277 | Липсва trait за `.collect_vec()` | Добавяне на `itertools` или използване на `.collect()` | ✅ Не е необходимо |

---

## Команди за проверка

```bash
# Чист билд без бенчове
cargo clean -p zhar_core
cargo check --all-features
cargo test --all-features

# Бенчове (само когато искаш)
cargo bench --features benchmarks
```





