# Как да рестартираш rust-analyzer

## Метод 1: Command Palette (Препоръчително)
1. Натисни `Ctrl+Shift+P` (или `Cmd+Shift+P` на Mac)
2. Напиши: `rust-analyzer: Restart server`
3. Натисни Enter

## Метод 2: Ръчен рестарт на процеса
```bash
pkill rust-analyzer
# След това рестартирай Cursor/VS Code
```

## Метод 3: Пълен рестарт на Cursor/VS Code
1. Затвори напълно Cursor/VS Code
2. Отвори отново
3. Изчакай rust-analyzer да се зареди (няколко секунди)

## Проверка дали работи
1. Отвори `rust_core/src/lib.rs`
2. Напиши някакъв код
3. Провери дали autocomplete работи
4. Провери дали diagnostics се показват в Problems панела
