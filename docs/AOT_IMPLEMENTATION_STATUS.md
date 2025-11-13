# AOT Компилация - Статус на имплементация

## Преглед

AOT (Ahead-Of-Time) компилацията позволява на ЖАР да компилира код до native машинен код преди изпълнение, осигурявайки максимална производителност.

## Текущ статус

### ✅ Завършено

1. **Архитектура и структура**
   - Rust модул за AOT компилация (`rust_core/src/aot.rs`)
   - Python bindings (`rust_core/src/aot_python.rs`)
   - Интеграция в Python бекенд (`core/backend/compiler.py`)
   - CLI команда `zhar build`

2. **IR сериализация**
   - Типизиран IR сериализира до JSON
   - Предаване на IR данни към Rust бекенд
   - Поддръжка за различни целеви платформи (exe, so, dll, dylib)

3. **Интеграция**
   - Python → Rust FFI готов
   - Автоматично определяне на платформата
   - Конфигурация за оптимизации

### ⚠️ В процес

1. **Cranelift код генерация**
   - Структурата е готова
   - Изисква пълна интеграция с Cranelift API
   - Проблем: Cranelift API е сложен и изисква правилна конфигурация

### 📋 TODO

1. **Пълна имплементация на код генерация**
   - Интеграция с Cranelift JITBuilder
   - Парсиране на IR структурата
   - Генериране на native код чрез Cranelift
   - Оптимизации според конфигурацията

2. **Тестване**
   - Прости програми
   - Функции
   - По-сложни конструкции

3. **Документация**
   - Примери за използване
   - Оптимизации
   - Troubleshooting

## Използване

### Текущо (placeholder)

```python
from core.frontend import compile_to_typed_ir
from core.backend import compile_ir_to_native, CompilationTarget

# Компилирай до типизиран IR
ir, errors = compile_to_typed_ir("нека x = 10\nпечат x")

# Компилирай до native код
target = CompilationTarget.native_so(output_path="program.so")
native_code = compile_ir_to_native(ir, target)

# За сега native_code е празен (placeholder)
# В бъдеще ще съдържа реален native код
```

### CLI

```bash
# Компилирай до native код
zhar build program.zhar

# С опции
zhar build -p exe -o program.exe program.zhar
zhar build -p so -o program.so program.zhar
```

## Следващи стъпки

1. **Пълна интеграция с Cranelift**
   - Изучаване на Cranelift API
   - Правилна конфигурация на ISA
   - Генериране на native код

2. **Тестване**
   - Прости програми
   - Функции
   - По-сложни конструкции

3. **Оптимизации**
   - Constant folding
   - Dead code elimination
   - Function inlining

## Проблеми и решения

### Проблем: Cranelift API сложност

**Решение:** Опростена имплементация за сега, пълна интеграция в следващата стъпка.

### Проблем: ISA конфигурация

**Решение:** Използване на `cranelift-native` за автоматично определяне на ISA.

## Ресурси

- [Cranelift документация](https://cranelift.dev/)
- [Cranelift API reference](https://docs.rs/cranelift-codegen/)
- [Cranelift JIT пример](https://github.com/bytecodealliance/wasmtime/tree/main/cranelift/jit)

