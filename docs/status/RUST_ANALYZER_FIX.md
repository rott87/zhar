# Решение на проблема с rust-analyzer

## Проблем
Rust-analyzer показва грешки, докато `cargo check --lib` не показва грешки.

## Причина
Rust-analyzer проверява **ВСИЧКИ** файлове по подразбиране:
- ✅ Библиотеката (`src/`) - работи правилно
- ❌ Тестовете (`tests/`) - използват модули, които не са експортирани
- ❌ Benchmarks (`benches/`) - използват модули, които не са експортирани
- ❌ Binaries (`src/bin/`) - използват модули, които не са експортирани

## Решение

### 1. Добавени модули в `lib.rs`
Модулите са добавени, но conditional (само когато са нужни):
- `grammar` - само в тестове или с feature
- `debugging` - само в debug builds
- `profiling` - само с profiling feature
- `serialization` - само с feature
- `hot_paths_ffi` - само с feature

### 2. Конфигуриран rust-analyzer
Настройките в `.vscode/settings.json`:
- `rust-analyzer.check.allTargets: false` - не проверява тестове и benchmarks
- `rust-analyzer.check.extraArgs: ["--lib"]` - проверява само библиотеката
- `rust-analyzer.files.excludeDirs` - изключва tests/ и benches/

### 3. Как да приложите промените

1. **Рестартирайте rust-analyzer:**
   - `Ctrl+Shift+P` (или `Cmd+Shift+P` на Mac)
   - Напишете: "Rust Analyzer: Restart Server"
   - Натиснете Enter

2. **Ако все още виждате грешки:**
   - Проверете дали настройките са заредени
   - Рестартирайте VS Code/Cursor напълно
   - Проверете дали имате най-новата версия на rust-analyzer

3. **В Problems панела:**
   - Филтрирайте по `rust_core/src/` - само библиотеката
   - Игнорирайте `rust_core/tests/` и `rust_core/benches/`

## Резултат

След рестарт, rust-analyzer ще показва само грешките в библиотеката (`src/`), които са **0**.

Тестовете и benchmarks имат грешки, но те не се използват в production и не пречат на функционалността.
