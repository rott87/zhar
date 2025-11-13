# 🚀 CI Quick Start Guide

## Бърз старт за CI/CD

### Стъпка 1: Регистрация на Runner (5 минути)

```bash
# Изпълни setup скрипта
cd scripts
./setup_self_hosted_runner.sh

# Следвай инструкциите:
# 1. Вземи registration token от Gitea
# 2. Въведи token-а когато се поиска
# 3. Избери да инсталираш като service
```

**Откъде да вземеш token:**
- Отиди в: `https://git.vi-lab.eu/orion/zhar/settings/actions/runners`
- Кликни "New Runner" → "Linux"
- Копирай token-а

### Стъпка 2: Проверка (1 минута)

```bash
# Провери дали runner-ът работи
./scripts/monitor_ci.sh

# Или ръчно:
sudo systemctl status actions.runner.*
```

### Стъпка 3: Тестване (2 минути)

```bash
# Тествай локално преди push
./scripts/test_ci_locally.sh

# Ако всичко минава, push-ни промените
git add .
git commit -m "test: trigger CI"
git push
```

### Стъпка 4: Проверка на резултатите

1. Отиди в Gitea: `https://git.vi-lab.eu/orion/zhar/actions`
2. Виж последния workflow run
3. Провери дали всички jobs са зелени ✅

---

## 📋 Често срещани проблеми

### Runner не се свързва

```bash
# Проверка на статус
sudo systemctl status actions.runner.*

# Рестартиране
sudo systemctl restart actions.runner.*

# Проверка на логове
sudo journalctl -u actions.runner.* -f
```

### Тестове не минават локално

```bash
# Тествай ръчно
cd rust_core
cargo test --lib --all-features

# Проверка на форматиране
cargo fmt -- --check

# Проверка на clippy
cargo clippy --all-targets --all-features
```

### Benchmarks не работят

```bash
# Инсталирай cargo-criterion
cargo install cargo-criterion --locked

# Тествай
cd rust_core
cargo bench --features benchmarks
```

---

## 🔧 Полезни команди

### Мониторинг

```bash
# Статус на runner
./scripts/monitor_ci.sh

# Логове в реално време
sudo journalctl -u actions.runner.* -f

# Проверка на CI setup
./scripts/verify_ci_setup.sh
```

### Тестване

```bash
# Локално тестване (като CI)
./scripts/test_ci_locally.sh

# Само unit тестове
cd rust_core && cargo test --lib

# Само benchmarks
cd rust_core && cargo bench --features benchmarks
```

### Очистване

```bash
# Очистване на Cargo кеш
cargo clean
rm -rf ~/.cargo/registry/cache/*

# Очистване на target директории
find . -name target -type d -exec rm -rf {} +
```

---

## 📊 Очаквани резултати

### Успешен CI Run

```
✅ Unit Tests - success
✅ Conformance Tests - success  
✅ Performance Tests - success
✅ CI Status - success
```

### Време за изпълнение

- Unit Tests: ~2-5 минути
- Conformance Tests: ~1-3 минути
- Performance Tests: ~5-10 минути
- **Общо:** ~10-20 минути

---

## 🎯 Следващи стъпки

1. ✅ Регистрирай runner
2. ✅ Тествай локално
3. ✅ Push-ни промени
4. ✅ Провери резултатите в Gitea

**Готово!** CI ще работи автоматично при всеки push.

---

За повече информация виж:
- `docs/CI_SETUP.md` - Пълен setup guide
- `.github/workflows/README_SELF_HOSTED_RUNNER.md` - Runner инструкции
- `CI_SETUP_FINAL.md` - Финален отчет

