# VS Code настройки за ЖАР проект

## Rust Toolchain

Проектът използва `rust-toolchain.toml` за автоматично управление на Rust версията и компонентите.

### Инсталирани компоненти:
- ✅ `rust-analyzer` - LSP сървър (заменя остарелия RLS)
- ✅ `rustfmt` - код форматиране
- ✅ `clippy` - линтер и статичен анализ

## Rust Analyzer настройки

Настройките в `.vscode/settings.json` са оптимизирани за:
- **LSP проекта** (`lsp/Cargo.toml`) - Language Server Protocol сървър за ЖАР
- **Rust Core проекта** (`rust_core/Cargo.toml`) - основният Rust core

### Оптимизации за производителност:
- Изключени тежки директории от индексиране (`build/`, `std/`, `target/`)
- Проверка на код при запазване с `clippy`
- Автоматичен import на модули
- Inlay hints за типове и параметри

## Tasks

Достъпни задачи в VS Code (Ctrl+Shift+P → "Tasks: Run Task"):

- **cargo: check (LSP)** - проверка на LSP проекта
- **cargo: build (LSP)** - компилация на LSP проекта
- **cargo: test (LSP)** - тестове за LSP проекта
- **cargo: check (Rust Core)** - проверка на Rust Core проекта
- **cargo: build (Rust Core)** - компилация на Rust Core проекта

## Миграция от RLS към rust-analyzer

RLS (Rust Language Server) беше официално спрян и заменен от rust-analyzer. Всички настройки са актуализирани за използване на rust-analyzer.

### Защо rust-analyzer?
- ⚡ По-бърз и по-точен
- 🔧 По-добра поддръжка за async/await (важно за `tower-lsp` и `tokio`)
- 📦 По-добра интеграция с Cargo workspace-ове
- 🛠️ По-богати възможности за рефакториране

## Проверка на инсталацията

```bash
# Проверка на инсталираните компоненти
rustup component list --toolchain stable-x86_64-unknown-linux-gnu | grep rust-analyzer

# Тест на компилация
cd lsp && cargo check
cd ../rust_core && cargo check
```

## Рестартиране на VS Code

След инсталацията на rust-analyzer, препоръчително е да рестартирате VS Code за да се активират всички настройки.











