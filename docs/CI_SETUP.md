# CI/CD Setup Guide - ЖАР Rust Core

## 📋 Преглед

Този проект използва **GitHub Actions** с **self-hosted runners** за CI/CD. Workflow-ът включва:

- ✅ **Unit тестове** - Всички Rust unit тестове
- ✅ **Conformance тестове** - Property-based и integration тестове  
- ✅ **Performance тестове** - Criterion benchmarks

## 🚀 Бърз старт

### 1. Регистрация на Self-Hosted Runner

#### Автоматична инсталация

```bash
# Изтегли и изпълни setup скрипта
cd scripts
./setup_self_hosted_runner.sh
```

#### Ръчна инсталация

Вижте `.github/workflows/README_SELF_HOSTED_RUNNER.md` за пълни инструкции.

### 2. Проверка на Runner

1. Отидете в GitHub: `Settings` → `Actions` → `Runners`
2. Проверете дали runner-ът е онлайн и idle
3. Labels трябва да включват: `self-hosted`, `ubuntu-latest`, `linux`

### 3. Тестване на CI

```bash
# Push промяна за да задейства CI
git commit --allow-empty -m "test: trigger CI"
git push
```

## 📊 Workflow Jobs

### 🧪 Unit Tests Job

**Име:** `unit-tests`  
**Runner:** `self-hosted, ubuntu-latest`  
**Стъпки:**
1. Checkout код
2. Setup Rust toolchain
3. Cache Cargo dependencies
4. Check formatting (rustfmt)
5. Run clippy
6. Run `rust_core` unit tests
7. Run `std/core` unit tests

**Очакван резултат:** ✅ Всички тестове минават

### ✅ Conformance Tests Job

**Име:** `conformance-tests`  
**Runner:** `self-hosted, ubuntu-latest`  
**Зависимости:** `unit-tests`  
**Стъпки:**
1. Checkout код
2. Setup Rust toolchain
3. Cache Cargo dependencies
4. Run property-based tests
5. Run integration tests
6. Run workspace tests

**Очакван резултат:** ✅ Всички conformance тестове минават

### ⚡ Performance Tests Job

**Име:** `performance-tests`  
**Runner:** `self-hosted, ubuntu-latest`  
**Зависимости:** `unit-tests`  
**Стъпки:**
1. Checkout код
2. Setup Rust toolchain
3. Cache Cargo dependencies
4. Install cargo-criterion
5. Run Criterion benchmarks
6. Upload benchmark results

**Очакван резултат:** ✅ Benchmarks се изпълняват успешно

## 📈 CI Badge

### Добавяне в README

Бейджът е вече добавен в `README.md`:

```markdown
![CI](https://github.com/zhar-dev/zhar/workflows/Rust%20CI%20-%20Complete/badge.svg)
```

### Статуси

- 🟢 **Зелен** - Всички тестове минават
- 🔴 **Червен** - Някои тестове не минават
- 🟡 **Жълт** - Тестовете се изпълняват

## 🔧 Конфигурация

### Environment Variables

Workflow-ът използва:
- `CARGO_TERM_COLOR=always` - Цветен output
- `RUST_BACKTRACE=1` - Backtraces при грешки

### Cache Strategy

Cargo кешът се съхранява за:
- `~/.cargo/bin/`
- `~/.cargo/registry/`
- `rust_core/target/`
- `std/target/`

**Key:** `${{ runner.os }}-cargo-${{ hashFiles('**/Cargo.lock') }}`

## 🐛 Troubleshooting

### Runner не се свързва

```bash
# Проверка на статус
sudo systemctl status actions.runner.*

# Рестартиране
sudo systemctl restart actions.runner.*
```

### Тестове не минават

```bash
# Локално тестване
cd rust_core
cargo test --lib --all-features

cd ../std/core
cargo test --lib --all-features
```

### Benchmarks не работят

```bash
# Инсталиране на cargo-criterion
cargo install cargo-criterion --locked

# Локално тестване
cd rust_core
cargo bench --features benchmarks
```

## 📝 Допълнителни ресурси

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Self-Hosted Runners](https://docs.github.com/en/actions/hosting-your-own-runners)
- [Criterion Documentation](https://github.com/bheisler/criterion.rs)

