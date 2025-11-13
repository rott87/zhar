# AOT Компилация - Ръководство за употреба

## Базово използване

### Python API

```python
from core.frontend import compile_to_typed_ir
from core.backend import compile_ir_to_native, CompilationTarget

# Стъпка 1: Компилирай до типизиран IR
source = """
нека x = 10
нека y = 20
нека z = x + y
"""

ir, errors = compile_to_typed_ir(source, strict_types=False)
if errors:
    print(f"Грешки: {errors}")
    exit(1)

# Стъпка 2: Компилирай до native код
target = CompilationTarget.native_so(output_path="program.o")
native_code = compile_ir_to_native(ir, target)

# native_code съдържа обектен файл (.o)
print(f"Генерирани {len(native_code)} bytes native код!")
```

### Записване на обектен файл

```python
# Запиши обектния файл
with open("program.o", "wb") as f:
    f.write(native_code)

print("Обектният файл е записан в program.o")
print("Може да се свърже с linker за създаване на изпълним файл")
```

## Различни целеви платформи

### Native обектен файл

```python
target = CompilationTarget.native_so(output_path="program.o")
native_code = compile_ir_to_native(ir, target)
```

### Shared library (.so на Linux)

```python
target = CompilationTarget.native_so(output_path="program.so")
native_code = compile_ir_to_native(ir, target)
```

### Executable (.exe на Windows)

```python
target = CompilationTarget.native_exe(output_path="program.exe")
native_code = compile_ir_to_native(ir, target)
```

## Примери

### Пример 1: Проста аритметика

```python
source = """
нека x = 10
нека y = 20
нека z = x + y
"""
```

### Пример 2: По-сложна аритметика

```python
source = """
нека a = 5
нека b = 3
нека c = a * b - 2
"""
```

### Пример 3: Сравнения

```python
source = """
нека x = 10
нека y = 20
нека result = x < y
"""
```

## Linking на обектни файлове

### С gcc/clang

```bash
# Linux/macOS
gcc program.o -o program
# или
clang program.o -o program

# Windows (с MinGW)
gcc program.o -o program.exe
```

### С rustc

```bash
# Rust може да свърже обектни файлове
rustc --crate-type bin program.o -o program
```

## Ограничения

### Поддържани инструкции

- ✅ Всички аритметични операции
- ✅ Всички сравнения
- ✅ Логически операции
- ✅ Stack операции
- ✅ Променливи (с Cranelift locals)
- ✅ RETURN

### Частично поддържани

- ⚠️ JUMP, JUMP_IF_FALSE, JUMP_IF_TRUE (placeholder)
- ⚠️ CALL (placeholder)
- ⚠️ BUILD_LIST, BUILD_DICT (placeholder)
- ⚠️ PUSH_STRING (placeholder)

### Неподдържани

- 📋 Пълна имплементация на control flow
- 📋 Пълна имплементация на колекции
- 📋 Linking до изпълними файлове (нуждае от системен linker)

## Следващи стъпки

1. **Пълна имплементация на control flow**
   - Multiple blocks за JUMP
   - Conditional branches

2. **Пълна имплементация на колекции**
   - Heap allocation
   - Runtime calls

3. **Linking интеграция**
   - Автоматично linking с системен linker
   - Генериране на изпълними файлове

4. **Оптимизации**
   - Constant folding
   - Dead code elimination

