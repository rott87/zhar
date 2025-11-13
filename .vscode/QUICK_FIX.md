# Бързо решение за rust-analyzer

## Проблем
Rust-analyzer не работи или е на пауза.

## Решение (30 секунди)

### Стъпка 1: Рестарт
```
Ctrl+Shift+P -> "rust-analyzer: Restart server"
```

### Стъпка 2: Ако не работи
```
pkill rust-analyzer
# След това рестартирай Cursor/VS Code
```

### Стъпка 3: Проверка
- Отвори `rust_core/src/lib.rs`
- Напиши: `let test = 5;`
- Провери дали autocomplete работи

## Конфигурация
Файл: `.vscode/settings.json`
- `linkedProjects: ["rust_core/Cargo.toml"]` ✅

## Ако все още не работи
Кажи какво точно не работи и ще оправим!
