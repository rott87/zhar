# Редактор и инструменти за ЖАР

Този документ описва настройките на редактор и инструменти за разработка на ЖАР.

## Преглед

ЖАР използва следните инструменти за качество на кода:

- **Правопис**: cSpell с @cspell/dict-bg-bg (български речник)
- **Python форматиране**: black, ruff (UTF-8 encoding)
- **Rust форматиране**: rustfmt (UTF-8 encoding)
- **C++ форматиране**: clang-format, clang-tidy (UTF-8 encoding)
- **Pre-commit hooks**: автоматична проверка преди commit

## Правопис (cSpell)

### Конфигурация

Файл: `cspell.json`

```json
{
  "version": "0.2",
  "language": "en,bg",
  "dictionaries": [
    "bg",
    "en",
    "en-gb",
    "en-us",
    "companies",
    "softwareTerms",
    "typescript",
    "node",
    "html",
    "css",
    "bash",
    "rust",
    "python"
  ]
}
```

### Използване

cSpell автоматично проверява правописа на всички файлове в проекта. За да игнорираш определени пътища, използвай `ignorePaths` в `cspell.json`.

## Python форматиране

### Black

**Конфигурация**: `pyproject.toml`

```toml
[tool.black]
line-length = 88
target-version = ['py310', 'py311', 'py312']
skip-string-normalization = true  # Запазва оригиналните низове (UTF-8/кирилица)
```

**UTF-8 поддръжка**: Black автоматично поддържа UTF-8 encoding и кирилица. Опцията `skip-string-normalization` запазва оригиналните низове без нормализация.

### Ruff

**Конфигурация**: `pyproject.toml`

```toml
[tool.ruff]
line-length = 88
target-version = "py311"

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

**UTF-8 поддръжка**: Ruff автоматично поддържа UTF-8 encoding и кирилица.

### Използване

```bash
# Форматиране с black
black core/ cli/ tests/

# Форматиране с ruff
ruff format core/ cli/ tests/

# Linting с ruff
ruff check core/ cli/ tests/
```

## Rust форматиране

### rustfmt

**Конфигурация**: `rustfmt.toml` (в root и `rust_core/`)

```toml
edition = "2021"
max_width = 100
tab_spaces = 4
newline_style = "Unix"
```

**UTF-8 поддръжка**: rustfmt автоматично поддържа UTF-8 encoding и кирилица. Rust използва UTF-8 по подразбиране за всички низове.

### Използване

```bash
# Форматиране на Rust код
cd rust_core
cargo fmt

# Проверка на форматиране
cargo fmt -- --check
```

## C++ форматиране

### clang-format

**Конфигурация**: `.clang-format`

```yaml
BasedOnStyle: LLVM
IndentWidth: 4
TabWidth: 4
UseTab: Never
ColumnLimit: 100
```

**UTF-8 поддръжка**: clang-format автоматично поддържа UTF-8 encoding и кирилица. Всички C++ файлове трябва да са в UTF-8 encoding.

### clang-tidy

**Конфигурация**: `.clang-tidy`

```yaml
Checks: >
  -*,
  bugprone-*,
  cert-*,
  clang-analyzer-*,
  cppcoreguidelines-*,
  modernize-*,
  performance-*,
  portability-*,
  readability-*
```

**UTF-8 поддръжка**: clang-tidy автоматично поддържа UTF-8 encoding и кирилица.

### Използване

```bash
# Форматиране на C++ код
clang-format -i core/native/cpp/**/*.cpp core/native/cpp/**/*.h

# Проверка на форматиране
clang-format --dry-run --Werror core/native/cpp/**/*.cpp

# Проверка с clang-tidy
clang-tidy core/native/cpp/**/*.cpp -- -Icore/native/cpp/include
```

## Pre-commit hooks

### Конфигурация

Файл: `.pre-commit-config.yaml`

### Hooks

1. **check-encoding** - Проверка на UTF-8 encoding
2. **check-added-large-files** - Проверка за големи файлове
3. **end-of-file-fixer** - Поправяне края на файловете
4. **mixed-line-ending** - Проверка за mixed line endings
5. **check-xml** - Проверка на XML файлове
6. **check-json** - Проверка на JSON файлове
7. **check-yaml** - Проверка на YAML файлове
8. **check-toml** - Проверка на TOML файлове
9. **check-merge-conflict** - Проверка за merge конфликти
10. **check-ast** - Проверка на Python AST
11. **trailing-whitespace** - Премахване на излишни интервали
12. **black** - Форматиране на Python код
13. **ruff** - Linting и форматиране на Python код
14. **isort** - Сортиране на imports
15. **mypy** - Проверка на типове
16. **bandit** - Security scanning
17. **cargo-fmt** - Форматиране на Rust код
18. **cargo-clippy** - Linting на Rust код

### Инсталация

```bash
# Инсталиране на pre-commit hooks
pre-commit install

# Ръчно изпълнение на hooks
pre-commit run --all-files

# Изпълнение на конкретен hook
pre-commit run black --all-files
pre-commit run ruff --all-files
pre-commit run cargo-fmt --all-files
```

## UTF-8 encoding

### Общи правила

1. **Всички файлове** трябва да са в UTF-8 encoding
2. **Кирилица** се поддържа във всички форматиращи инструменти
3. **Няма конфликт** между форматиращите инструменти и кирилица
4. **Encoding проверка** се извършва автоматично чрез pre-commit hooks

### Проверка на encoding

```bash
# Проверка на encoding с check-encoding hook
pre-commit run check-encoding --all-files

# Ръчна проверка на encoding
file -i core/lexer.py
file -i rust_core/src/lib.rs
file -i core/native/cpp/frontend/lexer.cpp
```

### Настройка на редактор

#### VS Code

```json
{
  "files.encoding": "utf8",
  "files.autoGuessEncoding": false,
  "files.eol": "\n",
  "editor.formatOnSave": true,
  "editor.defaultFormatter": "ms-python.black-formatter",
  "[rust]": {
    "editor.defaultFormatter": "rust-lang.rust-analyzer",
    "editor.formatOnSave": true
  },
  "[cpp]": {
    "editor.defaultFormatter": "ms-vscode.cpptools",
    "editor.formatOnSave": true
  }
}
```

#### Vim/Neovim

```vim
set encoding=utf-8
set fileencoding=utf-8
set fileencodings=utf-8
set fileformats=unix
set tabstop=4
set shiftwidth=4
set expandtab
```

#### Emacs

```elisp
(prefer-coding-system 'utf-8)
(set-default-coding-systems 'utf-8)
(set-terminal-coding-system 'utf-8)
(set-keyboard-coding-system 'utf-8)
(setq default-buffer-file-coding-system 'utf-8)
```

## Чеклист за разработчици

### При добавяне на нов файл

- [ ] Файлът е в UTF-8 encoding
- [ ] Файлът завършва с нов ред
- [ ] Няма trailing whitespace
- [ ] Форматиран според стандартите (black/rustfmt/clang-format)

### При commit

- [ ] Pre-commit hooks преминават успешно
- [ ] Всички файлове са форматирани
- [ ] Няма encoding грешки
- [ ] Няма merge конфликти

### При pull request

- [ ] Всички pre-commit hooks преминават
- [ ] Кодът е форматиран според стандартите
- [ ] Няма encoding проблеми
- [ ] Правописът е проверен (cSpell)

## Референции

- [Black Documentation](https://black.readthedocs.io/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [rustfmt Documentation](https://rust-lang.github.io/rustfmt/)
- [clang-format Documentation](https://clang.llvm.org/docs/ClangFormat.html)
- [clang-tidy Documentation](https://clang.llvm.org/extra/clang-tidy/)
- [Pre-commit Documentation](https://pre-commit.com/)
- [cSpell Documentation](https://cspell.org/)

---

**Дата на създаване:** ноември 2025  
**Версия:** 1.0  
**Статус:** ✅ Имплементирано

