# Инструкции за Компилация на Rust Ядро

## ⚠️ Python 3.14 Съвместимост

Rust ядрото използва PyO3 0.22.6, който не поддържа официално Python 3.14. 

**ВАЖНО:** За да компилираш с Python 3.14, **задължително** задай environment variable:

```bash
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
```

Без този environment variable, компилацията ще се провали с грешка:
```
error: the configured Python interpreter version (3.14) is newer than PyO3's maximum supported version (3.13)
```

## Начини за компилация

### Вариант 1: Използвай wrapper скрипта

```bash
cd rust_core
./build_wrapper.sh check
./build_wrapper.sh build --release
./build_wrapper.sh test
```

### Вариант 2: Задай environment variable ръчно

```bash
cd rust_core
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
cargo check
cargo build --release
cargo test
```

### Вариант 3: Използвай direnv (ако е инсталиран)

```bash
cd rust_core
# direnv автоматично зарежда .envrc
cargo check
```

### Вариант 4: Добави в shell profile

Добави в `~/.bashrc` или `~/.zshrc`:

```bash
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
```

## Тестови скриптове

Всички тестови скриптове вече включват `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1`:

- `test_rust_core_lightweight.sh` - Лекотегло тестване
- `quick_test.sh` - Бързо тестване

## Референции

- `docs/PYTHON_3_14_COMPATIBILITY.md` - Пълна документация
- Issue: NATIVE-001 в `docs/STABILIZATION_ISSUES.md`

