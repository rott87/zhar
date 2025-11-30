# Changelog

Всички значими промени в този проект се документират тук.

Форматът е базиран на [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
и проектът следва [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Нови модули в процес на разработка

### Changed
- Подобрения в процес

### Fixed
- Бъгове в процес на поправка

---

## [3.1.0] - 2024-11-30

### Added

#### Екосистема
- **ZPM v2** с `publish`, `search`, `info`, `list` команди
- **8 официални модула**:
  - `zhar-http` - HTTP клиент
  - `zhar-http-server` - REST сървър с middleware
  - `zhar-json` - JSON парсване и генериране
  - `zhar-yaml` - YAML поддръжка
  - `zhar-cli` - CLI инструменти (аргументи, цветове, progress bar)
  - `zhar-crypto` - Криптография (hash, sign, encrypt)
  - `zhar-sqlite` - SQLite с QueryBuilder и миграции
  - `zhar-logging` - Структурирано логване

#### Cookbook
- 10 практически рецепти:
  - Mini Web API
  - REST Client с JWT/OAuth2
  - Worker Queue система
  - Web GUI приложение
  - File Processor
  - JSON Processing
  - Sorting Algorithms
  - Cyrillic Processing
  - Python Integration (NumPy, Pandas)
  - Rust Integration (PyO3, Rayon)

#### Language Specification v1.0
- Пълна документация: функции, класове, модули
- Unicode политика (UAX #31, NFC, UTS #39)
- Error модел с exception handling

#### Rust Core
- `runtime_metrics.rs` - Performance counters
- Instruction tracking, memory tracking, GC stats
- Function call profiling

#### CI/CD
- Runtime Policy: Rust=Production, Python=Reference, C++/Go=Experimental
- Allow-fail за experimental backends

### Changed
- LSP сървър обновен до v2.3.0
- Подобрена VS Code extension с snippets

### Fixed
- Коригирани prefix-и в snippets
- Unicode confusable detection подобрения

---

## [3.0.2] - 2024-11-15

### Added
- Cyrillic Core Hardening
- UTS #39 Confusable Detection
- Mixed-script warnings

### Changed
- Подобрена NFC нормализация
- Обновени Unicode библиотеки

### Fixed
- Homoglyph атака prevention
- Bidi override защита

---

## [3.0.1] - 2024-11-01

### Added
- Базова LSP поддръжка
- VS Code extension v2.0
- Neovim конфигурация

### Fixed
- Parser edge cases
- Memory leaks в Rust core

---

## [3.0.0] - 2024-10-15

### Added
- **Rust Core** като основно ядро
- AOT компилация (experimental)
- Sandbox система
- ZPM package manager v1

### Changed
- **BREAKING**: Нов bytecode формат
- Реорганизирана стандартна библиотека

### Removed
- Legacy Python 2 поддръжка
- Deprecated модули

---

## [2.5.0] - 2024-09-01

### Added
- Класове и ООП
- Модулна система
- Exception handling

### Changed
- Подобрен parser
- По-бързо интерпретиране

---

## [2.0.0] - 2024-07-01

### Added
- **Python Core** като референтна имплементация
- Базова типова система
- Списъци и речници

### Changed
- **BREAKING**: Нов синтаксис за функции

---

## [1.0.0] - 2024-05-01

### Added
- Първа публична версия
- Базов интерпретатор
- Аритметични операции
- Условни конструкции
- Цикли

---

## Легенда

- **Added** - Нови функции
- **Changed** - Промени в съществуващи функции
- **Deprecated** - Функции, които ще бъдат премахнати
- **Removed** - Премахнати функции
- **Fixed** - Поправени бъгове
- **Security** - Сигурностни поправки

[Unreleased]: https://github.com/zhar-lang/zhar/compare/v3.1.0...HEAD
[3.1.0]: https://github.com/zhar-lang/zhar/compare/v3.0.2...v3.1.0
[3.0.2]: https://github.com/zhar-lang/zhar/compare/v3.0.1...v3.0.2
[3.0.1]: https://github.com/zhar-lang/zhar/compare/v3.0.0...v3.0.1
[3.0.0]: https://github.com/zhar-lang/zhar/compare/v2.5.0...v3.0.0
[2.5.0]: https://github.com/zhar-lang/zhar/compare/v2.0.0...v2.5.0
[2.0.0]: https://github.com/zhar-lang/zhar/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/zhar-lang/zhar/releases/tag/v1.0.0

