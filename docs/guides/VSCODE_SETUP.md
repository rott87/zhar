# Настройка на VS Code/Cursor за ЖАР проект

## Инсталиране на разширения

### Автоматично (препоръчително)
1. Отворете проекта в VS Code/Cursor
2. Натиснете `Ctrl+Shift+P` (или `Cmd+Shift+P` на Mac)
3. Напишете "Extensions: Show Recommended Extensions"
4. Инсталирайте всички препоръчани разширения

### Ръчно инсталиране

#### За Rust:
- **rust-analyzer** (rust-lang.rust-analyzer) - Основното разширение за Rust
- **Even Better TOML** (tamasfe.even-better-toml) - Поддръжка за Cargo.toml
- **crates** (serayuzgur.crates) - Управление на зависимости
- **CodeLLDB** (vadimcn.vscode-lldb) - Debugger за Rust

#### За Python:
- **Python** (ms-python.python) - Основното разширение за Python
- **Pylance** (ms-python.vscode-pylance) - Type checking и IntelliSense
- **mypy Type Checker** (ms-python.mypy-type-checker) - Статичен type checker

## Как да виждате предупрежденията

### В редактора:
- Предупрежденията се показват като подчертани линии под проблемния код
- Цветовете:
  - 🟡 Жълто = Предупреждение (warning)
  - 🔴 Червено = Грешка (error)
  - 🔵 Синьо = Информация (info)

### В Problems панела:
1. Натиснете `Ctrl+Shift+M` (или `Cmd+Shift+M` на Mac)
2. Или: View → Problems
3. Там ще видите всички предупреждения и грешки

### В Status Bar:
- В долния ляв ъгъл ще видите броя на проблемите
- Кликнете върху него, за да отворите Problems панела

## Команди за проверка

### Rust:
\`\`\`bash
# Проверка на всички предупреждения
cd rust_core && cargo check --lib

# С clippy (по-строги проверки)
cargo clippy --lib

# Само предупреждения
cargo check --lib 2>&1 | grep warning
\`\`\`

### Python:
\`\`\`bash
# Проверка с mypy
mypy core/

# Проверка на синтаксис
python3 -m py_compile core/*.py
\`\`\`

## Настройки

Файлът `.vscode/settings.json` вече е конфигуриран с:
- Автоматична проверка при запазване
- Показване на type hints
- Показване на всички предупреждения
- mypy type checking за Python

## Полезни команди

- `Ctrl+Shift+P` → "Rust Analyzer: Restart Server" - Рестартира rust-analyzer
- `Ctrl+Shift+P` → "Python: Select Interpreter" - Избира Python интерпретатор
- `Ctrl+Shift+P` → "Problems: Focus on Problems View" - Фокусира върху Problems панела
