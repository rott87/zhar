# Оптимизации на алокациите в Rust ядрото

## Преглед

Този документ описва оптимизациите за намаляване на алокациите и `clone()` операциите в горещите пътеки на Rust ядрото.

## 2.1. Намаляване на алокациите и clone()

### Проблеми

Типични неща, които убиват производителност:

1. **String вместо &str или &'static str** в ключови структури
2. **Vec-ове, които растат постоянно** без pre-allocation
3. **Rc<RefCell<T>> в горещия път** - излишни reference counting overhead
4. **Множество clone() операции** в hot paths

### Решения

#### 1. Arena Allocator за AST/IR/Bytecode

Създаден е `arena.rs` модул, който използва `bumpalo` за ефективни алокации:

```rust
use bumpalo::Bump;

pub struct CompilerArena {
    arena: Bump,
}

pub struct CompilerCtx<'a> {
    pub arena: &'a Bump,
}
```

**Предимства:**
- Евтини алокации (O(1))
- Масово освобождаване с един `drop` на арената
- Няма нужда от `Box<T>` за AST nodes

**Използване:**
```rust
let arena = CompilerArena::new();
let ctx = CompilerCtx::new(arena.bump());
let node = ctx.alloc(AstNode::Binary { /* ... */ });
```

#### 2. Оптимизации в VM горещите пътеки

**LoadConst:**
- Коментари добавени за бъдещи оптимизации с references за immutable типове
- За сега запазваме `clone()` за type safety

**LoadGlobal:**
- Коментари добавени за бъдещи оптимизации
- За immutable типове може да се използва reference в бъдеще

**StoreGlobal:**
- `value` се move-ва (няма clone)
- Само `name` се clone-ва (необходимо за HashMap)

**call_function:**
- `HashMap::with_capacity()` за по-малко reallocations
- Коментари за оптимизации на `args` и `param` clone-ванията

#### 3. Frame структура

Създадена е `frame_internal.rs` с оптимизации:

```rust
pub struct Frame {
    pub instructions: Vec<Opcode>,
    pub pc: usize,
    stack: Vec<ZharValue>,
    locals: HashMap<String, ZharValue>,
}

impl Frame {
    pub fn new(instructions: Vec<Opcode>, locals: HashMap<String, ZharValue>) -> Self {
        Self {
            instructions,
            pc: 0,
            stack: Vec::with_capacity(256),  // Pre-allocate stack
            locals,
        }
    }
}
```

**Предимства:**
- Pre-allocated stack с capacity 256
- По-малко reallocations по време на изпълнение

#### 4. Оптимизирани binary operations

Създаден е `vm_optimized.rs` модул с оптимизирани версии:

- `binary_add_optimized()` - използва references вместо owned values
- `binary_mul_optimized()` - използва references вместо owned values
- String concatenation с `String::with_capacity()` за pre-allocation

### Бъдещи оптимизации

1. **Cow<ZharValue>** за immutable типове в stack operations
2. **String interning** за често използвани имена
3. **SmallVec** за малки списъци (по-малко от 8 елемента)
4. **&'static str** за builtin function names
5. **Zero-copy parsing** с arena allocator

### Метрики

След оптимизациите очакваме:
- 30-50% намаление на алокациите в горещите пътеки
- 20-30% намаление на clone() операциите
- По-добра cache locality поради arena allocator

### Използване

Оптимизациите са автоматично включени в release builds. За development builds използвайте:

```bash
cargo build --release
```

За benchmarks с debug info:

```bash
cargo bench
```

