# ЖАР Standard Library - Rust Workspace

**Версия:** 2.2.5  
**Дата:** ноември 2025

## Архитектура

Стандартната библиотека е организирана като Rust workspace с отделни crates за всеки слой.

### Workspace структура

```
std/
├── Cargo.toml          # Workspace root
├── stdlib/             # Главен модул (реекспортира всички)
│   ├── Cargo.toml
│   └── lib.rs
├── core/               # Фундамент
│   ├── Cargo.toml
│   └── lib.rs
├── io/                 # Вход/Изход
│   ├── Cargo.toml
│   └── lib.rs
├── math/               # Математика
│   ├── Cargo.toml
│   └── lib.rs
├── net/                # Мрежа
│   ├── Cargo.toml
│   └── lib.rs
├── text/               # Текст
│   ├── Cargo.toml
│   └── lib.rs
├── crypto/             # Криптография
│   ├── Cargo.toml
│   └── lib.rs
├── data/               # Данни
│   ├── Cargo.toml
│   └── lib.rs
├── system/             # Системни
│   ├── Cargo.toml
│   └── lib.rs
├── async/              # Асинхронност
│   ├── Cargo.toml
│   └── lib.rs
├── json/               # Сериализация
│   ├── Cargo.toml
│   └── lib.rs
├── fs/                 # Файлова система
│   ├── Cargo.toml
│   └── lib.rs
└── ai/                 # Машинно обучение
    ├── Cargo.toml
    └── lib.rs
```

## Използване

### От главния модул

```rust
use zhar_stdlib::*;

// Всички слоеве са достъпни
use zhar_stdlib::core::*;
use zhar_stdlib::math::*;
use zhar_stdlib::net::*;
```

### От отделни crates

```rust
use zhar_std_core::*;
use zhar_std_math::*;
use zhar_std_net::*;
```

## Build

```bash
cd std
cargo build
```

## Зависимости

Всеки crate зависи само от необходимите слоеве:
- `core/` - няма зависимости (фундамент)
- `io/` - зависи от `core/`
- `math/` - зависи от `core/`
- `net/` - зависи от `core/` и `io/`
- `text/` - зависи от `core/`
- `crypto/` - зависи от `core/`
- `data/` - зависи от `core/`
- `system/` - зависи от `core/`
- `async/` - зависи от `core/`
- `json/` - зависи от `core/`
- `fs/` - зависи от `core/` и `io/`
- `ai/` - зависи от `core/` и `math/`

## Главен модул (stdlib)

Главният модул `stdlib` реекспортира всички слоеве:

```rust
pub mod core;
pub mod io;
pub mod math;
pub mod net;
pub mod text;
pub mod crypto;
pub mod data;
pub mod system;
pub mod async;
pub mod json;
pub mod fs;
pub mod ai;
```

---

**🇧🇬 Rust Workspace структура - модулна и разширяема стандартна библиотека! 🇧🇬**

