# Rust Analyzer Status

## Проверка на статуса

1. **Процесът работи**: `ps aux | grep rust-analyzer`
2. **Конфигурация**: `.vscode/settings.json`
3. **Workspace root**: `rust_core/`

## Команди за тестване

```bash
# Проверка на компилация
cd rust_core && cargo check --lib

# Проверка на rust-analyzer
cd rust_core && cargo check --message-format=json 2>&1 | head -5
```

## Рестарт на rust-analyzer

В VS Code/Cursor:
1. Command Palette (Ctrl+Shift+P)
2. "rust-analyzer: Restart server"
