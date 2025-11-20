# Troubleshooting - Причини и Решения

## reference_runtime забива / смуче RAM

### Проблем

При извикване на `compile_and_run()` или `get_core_capabilities()` процесът забива или започва да използва много RAM.

### Причини

1. **Безкраен цикъл в `to_bytecode()`** (РЕШЕНО)
   - **Локация:** `core/frontend/typed_ir.py`, метод `to_bytecode()`
   - **Проблем:** В `while` цикълът за обработка на `main_chunk` не инкрементираше `i` във всички случаи
   - **Решение:** Добавен `i += 1` в края на цикъла, за да се гарантира прогресия

2. **Неправилно използване на `profiling_enabled`**
   - **Локация:** `core/reference_runtime.py`
   - **Проблем:** Опит за директно присвояване на `vm.profiling_enabled` (което е property без setter)
   - **Решение:** Използване на `vm.enable_profiling()` и `vm.disable_profiling()` методите

### Решение

#### 1. Поправка на безкрайния цикъл

В `core/frontend/typed_ir.py`, метод `to_bytecode()`:

```python
i = 0
while i < len(self.program.main_chunk):
    ir_instr = self.program.main_chunk[i]
    # ... обработка ...
    i += 1  # ВАЖНО: Инкрементирай i винаги
```

#### 2. Поправка на profiling

В `core/reference_runtime.py`:

```python
# Преди (грешно):
vm.profiling_enabled = execution_mode == "performance"

# След (правилно):
if execution_mode == "performance":
    vm.enable_profiling()
else:
    vm.disable_profiling()
```

### Проверка

След поправките, следният код трябва да работи бързо:

```python
from core.reference_runtime import compile_and_run, get_core_capabilities

print('Capabilities:', get_core_capabilities())
res = compile_and_run('нека x = 5\nвръщай x')
print('Result:', res)
```

### Предотвратяване

1. **Винаги инкрементирай броячи в `while` цикли** - дори когато имаш `continue` или `break`
2. **Използвай методи вместо директно присвояване** - когато имаш properties без setter
3. **Добави timeout в тестовете** - за да хванеш забивания рано

### Свързани файлове

- `core/frontend/typed_ir.py` - `to_bytecode()` метод
- `core/reference_runtime.py` - `compile_and_run()` функция
- `core/vm.py` - `VM` клас с `enable_profiling()` / `disable_profiling()`
