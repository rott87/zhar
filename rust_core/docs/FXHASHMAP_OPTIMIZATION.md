# Оптимизация с FxHashMap

## Преглед

Заменен е стандартният `HashMap` с `FxHashMap` (от `rustc-hash`) в критични места на VM за по-бърз hashing.

## Защо FxHashMap?

### Стандартен HashMap
- Използва **SipHash** - криптографски безопасен hash
- Защита срещу hash collision атаки
- По-бавен за малки/средни maps

### FxHashMap
- Използва **FxHash** - бърз, не-криптографски hash
- Оптимизиран за производителност
- Идеален за малки/средни maps в контролирана среда

## Промени

### 1. Cargo.toml
```toml
rustc-hash = "1.1"  # FxHashMap - по-бърз hashing
```

### 2. vm.rs
**Преди:**
```rust
use std::collections::HashMap;
globals: HashMap<String, ZharValue>,
```

**След:**
```rust
use rustc_hash::FxHashMap;
globals: FxHashMap<String, ZharValue>,
```

**Заменени места:**
- `ZharVM::globals` - глобални променливи
- `BuiltinFunctions::functions` - builtin функции
- `CallInfo::locals` - локални променливи в call stack
- Всички `HashMap::new()` → `FxHashMap::default()`

### 3. frame_internal.rs
**Преди:**
```rust
use std::collections::HashMap;
locals: HashMap<String, ZharValue>,
```

**След:**
```rust
use rustc_hash::FxHashMap;
locals: FxHashMap<String, ZharValue>,
```

## Очаквани подобрения

### Производителност
- **20-40% по-бърз lookup** за малки maps (< 100 елемента)
- **10-20% по-бърз lookup** за средни maps (100-1000 елемента)
- По-малко CPU cycles за hashing

### Памет
- Същият размер като стандартния HashMap
- Няма допълнителни overhead

## Безопасност

⚠️ **Важно:** FxHash не е криптографски безопасен и е уязвим към hash collision атаки. Това е приемливо за:
- VM globals/locals (контролирана среда)
- Builtin функции (статични данни)
- Internal структури (не от потребителски вход)

❌ **НЕ използвай FxHashMap за:**
- Потребителски вход (network, files)
- Публични API
- Критични за сигурност данни

## Тестване

След промените трябва да се тества:
- [ ] Функционалност - всички тестове минават
- [ ] Производителност - benchmark преди/след
- [ ] Регресии - няма забавяне в edge cases

## Резултати

Очакваме подобрение в:
- Global variable lookup
- Local variable lookup
- Builtin function lookup
- Function call overhead

