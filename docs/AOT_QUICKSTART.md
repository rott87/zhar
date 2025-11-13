# AOT Компилация - Бърз старт

## 🚀 За 5 минути

### Стъпка 1: Компилирай до типизиран IR

```python
from core.frontend import compile_to_typed_ir

source = """
нека x = 10
нека y = 20
нека z = x + y
"""

ir, errors = compile_to_typed_ir(source, strict_types=False)
if errors:
    print(f"Грешки: {errors}")
    exit(1)
```

### Стъпка 2: Компилирай до native код

```python
from core.backend import compile_ir_to_native, CompilationTarget

target = CompilationTarget.native_so(output_path="program.o")
native_code = compile_ir_to_native(ir, target)
```

### Стъпка 3: Запиши обектния файл

```python
with open("program.o", "wb") as f:
    f.write(native_code)

print(f"Генерирани {len(native_code)} bytes native код!")
```

### Стъпка 4: Свържи с linker

```bash
gcc program.o -o program
./program
```

## 📝 Пълен пример

```python
from core.frontend import compile_to_typed_ir
from core.backend import compile_ir_to_native, CompilationTarget

# 1. Компилирай до IR
source = """
нека x = 10
нека y = 20
нека z = x + y
"""

ir, errors = compile_to_typed_ir(source, strict_types=False)
if errors:
    print(f"Грешки: {errors}")
    exit(1)

# 2. Компилирай до native код
target = CompilationTarget.native_so(output_path="program.o")
native_code = compile_ir_to_native(ir, target)

# 3. Запиши файла
with open("program.o", "wb") as f:
    f.write(native_code)

print(f"✅ Генерирани {len(native_code)} bytes native код!")
print("✅ Обектният файл е готов за linking!")
```

## 🎯 Поддържани операции

### ✅ Пълно поддържани
- Аритметика: `+`, `-`, `*`, `/`, `%`
- Сравнения: `==`, `!=`, `<`, `<=`, `>`, `>=`
- Логически: `и`, `или`, `не`
- Променливи: `нека x = 10`
- RETURN: `върни стойност`

### ⚠️ Частично поддържани
- JUMP, CALL (placeholder)
- BUILD_LIST, BUILD_DICT (placeholder)
- PUSH_STRING (placeholder)

## 📚 Допълнителна информация

- **[AOT_USAGE.md](AOT_USAGE.md)** - Пълно ръководство за употреба
- **[AOT_INSTRUCTIONS.md](AOT_INSTRUCTIONS.md)** - Всички поддържани инструкции
- **[AOT_INDEX.md](AOT_INDEX.md)** - Индекс на всички документи

## ✅ Готово!

AOT компилацията работи! За подробности виж останалата документация.

