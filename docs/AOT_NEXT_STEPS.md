# AOT Компилация - Следващи стъпки

## Текущ статус

✅ **Завършено:**
- Архитектура и структура
- IR сериализация
- Python интеграция
- IR парсиране

⚠️ **В процес:**
- Cranelift код генерация (placeholder)

## Следващи стъпки за пълна имплементация

### 1. Изучаване на Cranelift API

**Ресурси:**
- [Cranelift документация](https://cranelift.dev/)
- [Cranelift API reference](https://docs.rs/cranelift-codegen/)
- [Cranelift JIT пример](https://github.com/bytecodealliance/wasmtime/tree/main/cranelift/jit)

**Ключови концепции:**
- `Function` - Cranelift функция
- `Signature` - Сигнатура на функция
- `InstBuilder` - Генериране на инструкции
- `Context` - Контекст за компилация
- `JITModule` - JIT модул за код генерация

### 2. Генериране на Cranelift IR

**Стъпки:**
1. Създаване на Cranelift `Function` от ЖАР IR
2. Мапване на ЖАР IR инструкции към Cranelift инструкции
3. Управление на стека и регистри
4. Обработка на control flow (jumps, calls)

**Пример:**
```rust
// ЖАР IR: PUSH_NUMBER(10)
// Cranelift: 
let val = ctx.ins().iconst(types::I64, 10);
```

### 3. Компилация до native код

**Стъпки:**
1. Инициализиране на Cranelift Context
2. Компилиране на функцията
3. Извличане на native код от JITModule
4. Linking и code emission

### 4. Оптимизации

**Опции:**
- Constant folding
- Dead code elimination
- Function inlining
- Loop optimizations

## Проблеми и решения

### Проблем: Cranelift API сложност

**Решение:** Постепенна имплементация:
1. Прости инструкции (PUSH_NUMBER, ADD)
2. Control flow (JUMP, CALL)
3. По-сложни конструкции

### Проблем: Stack management

**Решение:** Използване на Cranelift stack management или explicit register allocation.

### Проблем: Type system

**Решение:** Мапване на ЖАР типове към Cranelift типове:
- `число` → `I64` или `F64`
- `низ` → Pointer + length
- `булев` → `I8`

## Примерна имплементация

```rust
// Псевдокод за генериране на Cranelift функция
fn generate_cranelift_function(instructions: &[IRInstruction]) -> Function {
    let mut sig = Signature::new(CallConv::SystemV);
    let mut func = Function::with_name_signature("main", sig);
    
    let mut builder = FunctionBuilder::new(&mut func, &mut FunctionBuilderContext::new());
    
    for instr in instructions {
        match instr.op.as_str() {
            "PUSH_NUMBER" => {
                let val = builder.ins().iconst(types::I64, instr.arg.unwrap());
                // Push to stack
            }
            "ADD" => {
                let b = builder.ins().pop();
                let a = builder.ins().pop();
                let sum = builder.ins().iadd(a, b);
                builder.ins().push(sum);
            }
            // ... други инструкции
        }
    }
    
    func
}
```

## Времева оценка

- **Изучаване на Cranelift API:** 2-4 часа
- **Имплементация на прости инструкции:** 4-8 часа
- **Control flow и функции:** 8-16 часа
- **Тестване и оптимизация:** 4-8 часа

**Общо:** ~20-40 часа работа

## Заключение

Архитектурата е готова и работи. Следващата стъпка е пълна интеграция с Cranelift, която е сложна, но постижима задача.

