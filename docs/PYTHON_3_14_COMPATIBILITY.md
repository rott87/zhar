# Python 3.14 Съвместимост

## Проблем

PyO3 версия 0.22.6 (използвана в `rust_core`) не поддържа официално Python 3.14. При опит за компилация на Rust ядрото с Python 3.14 се появява грешка:

```
error: the configured Python interpreter version (3.14) is newer than PyO3's maximum supported version (3.13)
= help: set PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 to suppress this check and build anyway using the stable ABI
```

## Решение

Използваме `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1` environment variable, който позволява на PyO3 да използва stable ABI за forward compatibility.

### Как да използваш

#### При компилация на Rust ядрото:

**Вариант 1: Ръчно задаване**
```bash
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
cd rust_core
cargo check
cargo build --release
```

**Вариант 2: Използвай wrapper скрипта**
```bash
cd rust_core
./build_wrapper.sh check
./build_wrapper.sh build --release
```

**Вариант 3: Source environment файл**
```bash
cd rust_core
source .cargo_env.sh
cargo check
```

#### При тестване:

```bash
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
cd rust_core
cargo test
```

Или използвай тестовите скриптове (които вече включват environment variable):
```bash
cd rust_core
./test_rust_core_lightweight.sh
./quick_test.sh
```

#### В CI/CD:

Добави environment variable в build скрипта:

```yaml
# .github/workflows/rust.yml (пример)
env:
  PYO3_USE_ABI3_FORWARD_COMPATIBILITY: 1
```

### Защо работи

PyO3 използва stable ABI (Application Binary Interface) на Python, който е съвместим между версиите. Когато `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1` е зададен, PyO3 пропуска версионната проверка и използва stable ABI, който работи с Python 3.14.

### Ограничения

- Това е workaround, не официална поддръжка
- Може да има някои edge cases, които не са тествани
- Препоръчително е да се използва Python 3.11-3.13 за production, докато PyO3 не добави официална поддръжка

### Следващи стъпки

1. Следвай PyO3 releases за официална поддръжка на Python 3.14
2. Обновявай `rust_core/Cargo.toml` когато нова версия на PyO3 излезе с поддръжка
3. Премахни workaround-а след официална поддръжка

## Референции

- [PyO3 Documentation](https://pyo3.rs/)
- [Python Stable ABI](https://docs.python.org/3/c-api/stable.html)
- Issue: NATIVE-001 в `docs/STABILIZATION_ISSUES.md`

