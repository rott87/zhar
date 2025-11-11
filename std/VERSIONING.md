# Версиониране и стабилност на ЖАР Standard Library

**Версия:** 1.0.0  
**Дата:** ноември 2025

## Семантично версиониране

ЖАР Standard Library използва [Semantic Versioning](https://semver.org/) (SemVer):

- **MAJOR** (X.0.0): Breaking changes в API
- **MINOR** (0.X.0): Нови функционалности, backward compatible
- **PATCH** (0.0.X): Bug fixes, backward compatible

### Версии на crates

- **`zhar_std_core`**: `0.2.0` - Минимален core за embedded/VM
- **`zhar_stdlib`**: `1.0.0` - Главен модул (следва workspace версия)
- **Други crates**: `1.0.0` - Следват workspace версия

## Feature Flags

### Основни features

```toml
[features]
default = []
net = ["tokio"]           # Мрежови операции
crypto = ["ring"]         # Криптография
ai = ["onnxruntime"]      # Машинно обучение
full = ["net", "crypto", "ai"]  # Всички features
```

### Използване

#### Минимален build (без features)
```toml
[dependencies]
zhar_stdlib = { path = "../std/stdlib" }
```

#### С мрежови операции
```toml
[dependencies]
zhar_stdlib = { path = "../std/stdlib", features = ["net"] }
```

#### С всички features
```toml
[dependencies]
zhar_stdlib = { path = "../std/stdlib", features = ["full"] }
```

## Минимален Core (`zhar_std_core`)

Отделен crate `std-core` за embedded системи и VM:

```toml
[dependencies]
zhar_std_core = { path = "../std/std-core" }
```

### Характеристики

- **Няма зависимости** - минимален за embedded/VM
- **Само основни типове** - `нищо`, `булев`, `цяло`, `реално`, `низ`
- **Базови операции** - аритметика без външни библиотеки
- **Версия**: `0.2.0`

### Използване

```rust
use zhar_std_core::*;

let стойност1 = Стойност::Цяло(5);
let стойност2 = Стойност::Цяло(3);
let резултат = аритметика::събери(&стойност1, &стойност2);
```

## Стабилност на API

### Стабилни API

Всички публични функции имат:

1. **Стабилен подпис** - не се променя между patch версии
2. **Документация за съвместимост** - ясно посочена версия
3. **Deprecation policy** - минимум 2 версии преди премахване

### Пример за стабилен API

```rust
/// Събира две числа
///
/// # Стабилност
/// Стабилен API v0.2.0
pub fn събери(a: &Стойност, b: &Стойност) -> Option<Стойност> {
    // ...
}
```

### Deprecation

При deprecation на функция:

```rust
#[deprecated(since = "1.0.0", note = "Използвай нова_функция()")]
pub fn стара_функция() {
    // ...
}
```

## Версионна политика

### Breaking Changes

Breaking changes се случват само при:
- Major версия (1.0.0 → 2.0.0)
- Security fixes (може да нарушат API)

### Backward Compatibility

- **Minor версии**: Винаги backward compatible
- **Patch версии**: Винаги backward compatible
- **Deprecation**: Минимум 2 версии преди премахване

### Версионна матрица

| Crate | Версия | Статус |
|-------|--------|--------|
| `zhar_std_core` | 0.2.0 | Стабилен |
| `zhar_stdlib` | 1.0.0 | Стабилен |
| `zhar_std_net` | 1.0.0 | Стабилен (с `net` feature) |
| `zhar_std_crypto` | 1.0.0 | Стабилен (с `crypto` feature) |
| `zhar_std_ai` | 1.0.0 | Стабилен (с `ai` feature) |

## Миграция между версии

### От 0.2.0 към 1.0.0

Няма breaking changes - всички API са backward compatible.

### От 1.0.0 към 2.0.0 (бъдещо)

Ще има migration guide с ясни инструкции.

## Feature Flags по Crate

### `zhar_std_net`

```toml
[features]
default = []
net = ["tokio"]
```

### `zhar_std_crypto`

```toml
[features]
default = []
crypto = ["ring"]
```

### `zhar_std_ai`

```toml
[features]
default = []
ai = ["onnxruntime"]
```

### `zhar_stdlib`

```toml
[features]
default = []
net = ["zhar_std_net/net", "zhar_std_net"]
crypto = ["zhar_std_crypto/crypto", "zhar_std_crypto"]
ai = ["zhar_std_ai/ai", "zhar_std_ai"]
full = ["net", "crypto", "ai"]
```

## Best Practices

1. **Използвай минимални features** - включвай само това, което ти трябва
2. **Проверявай версиите** - използвай точни версии в production
3. **Следвай deprecation warnings** - мигрирай навреме
4. **Тествай с различни feature комбинации** - осигури че кодът работи

---

**🇧🇬 Семантично версиониране и стабилност - гаранция за качество! 🇧🇬**

