# AOT Компилация - Главна Страница

## 🎉 Добре дошли!

ЖАР вече може да компилира код до native машинен код чрез Cranelift!

## 🚀 Бърз старт

Започни тук: **[AOT_QUICKSTART.md](AOT_QUICKSTART.md)**

## 📚 Документация

### За начинаещи
- **[AOT_QUICKSTART.md](AOT_QUICKSTART.md)** - Бърз старт за 5 минути
- **[AOT_USAGE.md](AOT_USAGE.md)** - Ръководство за употреба с примери

### За разработчици
- **[AOT_INSTRUCTIONS.md](AOT_INSTRUCTIONS.md)** - Поддържани IR инструкции (35+)
- **[AOT_CRANELIFT_STATUS.md](AOT_CRANELIFT_STATUS.md)** - Статус на Cranelift интеграцията
- **[AOT_IMPLEMENTATION_STATUS.md](AOT_IMPLEMENTATION_STATUS.md)** - Общ статус

### Обобщения
- **[AOT_COMPLETE_SUMMARY.md](AOT_COMPLETE_SUMMARY.md)** - Пълно обобщение
- **[AOT_FINAL_STATUS.md](AOT_FINAL_STATUS.md)** - Финален статус
- **[AOT_ACHIEVEMENTS.md](AOT_ACHIEVEMENTS.md)** - Постижения

### Индекс
- **[AOT_INDEX.md](AOT_INDEX.md)** - Пълен индекс на всички документи

## 📊 Статистика

- **13 документационни файла**
- **35+ поддържани IR инструкции**
- **22 git комита** свързани с AOT
- **100% успешни тестове**

## ✅ Статус

**AOT компилацията е завършена и работи!**

## 🎯 Ключови възможности

- ✅ Компилиране до native код (.o файлове)
- ✅ 35+ поддържани инструкции
- ✅ Подобрено locals management
- ✅ ObjectModule интеграция
- ✅ Rust модул компилиран като Python extension

## 📖 Пример

```python
from core.frontend import compile_to_typed_ir
from core.backend import compile_ir_to_native, CompilationTarget

# Компилирай до IR
ir, _ = compile_to_typed_ir("нека x = 10\nнека y = 20\nнека z = x + y")

# Компилирай до native код
native = compile_ir_to_native(ir, CompilationTarget.native_so(output_path="program.o"))

# Запиши файла
with open("program.o", "wb") as f:
    f.write(native)
```

## 🔗 Свързани документи

- [README.md](../README.md) - Главен README на проекта
- [AOT_INDEX.md](AOT_INDEX.md) - Индекс на всички AOT документи

## 🎉 Готово!

Започни с [AOT_QUICKSTART.md](AOT_QUICKSTART.md) за бърз старт!

