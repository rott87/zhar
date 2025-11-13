# Rust Analyzer Fix Guide

## Проблем
Rust-analyzer не работи или е на пауза.

## Решения (опитай по ред):

### 1. Рестарт на rust-analyzer
- Command Palette (Ctrl+Shift+P)
- "rust-analyzer: Restart server"

### 2. Проверка на процеса
```bash
ps aux | grep rust-analyzer
```

### 3. Проверка на конфигурацията
- Файл: `.vscode/settings.json`
- Workspace root: `rust_core/`

### 4. Ако все още не работи:
- Рестартирай VS Code/Cursor напълно
- Провери дали rust-analyzer extension е инсталиран
- Провери дали има достатъчно памет

### 5. Ръчен рестарт на процеса
```bash
pkill rust-analyzer
# След това рестартирай VS Code/Cursor
```

### 6. Проверка на Cargo
```bash
cd rust_core
cargo check --lib
```

### 7. Ако проблемът продължава:
- Провери `.vscode/settings.json` за правилни настройки
- Провери дали `rust_core/Cargo.toml` е валиден
- Провери дали има достатъчно дисково пространство
