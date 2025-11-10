# Gaps and Risks - Addressed

Документация за адресираните празнини и рискове.

## 1. Parser/Optimizer "None access" и типови грешки

### Проблем
Сигнализират за нестабилни ръбове в компилационната тръба.

### Решение
- ✅ Добавени тестове за None access safety (`tests/test_parser_none_access.py`)
- ✅ Parser използва `_peek_safe()` за безопасен достъп до токени
- ✅ Optimizer проверява `instr.arg is not None` преди достъп
- ✅ Type errors се обработват правилно в compilation pipeline

### Тестове
```bash
pytest tests/test_parser_none_access.py -v -m critical
```

## 2. Std loader/импортирай

### Проблем
Отбелязано като "скоро"; без него DX страда.

### Решение
- ✅ Създаден `core/std_loader.py` с интегриран std loader
- ✅ Създаден `core/vm_import.py` за VM интеграция
- ✅ Интегриран в VM и CLI
- ✅ Поддръжка за импортиране на модули от std/

### Използване
```zhar
импортирай std/math
импортирай std/io
```

### Тестове
```bash
pytest tests/test_std_loader.py -v
```

## 3. Покритие и регресии

### Проблем
Gate е 70% — за core/grammar/VM е добре да се вдигне (≥85–90% за критичните пътеки).

### Решение
- ✅ Вдигнат coverage threshold до 80% глобално
- ✅ Критични пътеки: ≥85-90%
  - `core_vm = 90%`
  - `core_parser = 90%`
  - `core_grammar = 90%`
  - `core_compiler = 85%`
  - `core_optimizer = 85%`
  - `core_std_loader = 85%`
  - `core_bridges = 80%`

### Конфигурация
```toml
[tool.coverage.report.critical_paths]
core_vm = 90
core_parser = 90
core_grammar = 90
core_compiler = 85
core_optimizer = 85
core_std_loader = 85
core_bridges = 80
```

## 4. Интеграция на Rust в горещи пътеки

### Проблем
Има основи; нужни са ясни FFI точки за lex/parse/оптимизации/изчисления, и реални бенчове срещу Python VM.

### Решение
- ✅ Създаден `rust_core/src/grammar/ffi.rs` с FFI точки:
  - `FfiTokenizer` - lexer FFI
  - `FfiParser` - parser FFI
  - `FfiOptimizer` - optimizer FFI
  - `FfiComputation` - computation FFI
- ✅ Създаден `benchmarks/rust_vs_python_vm.py` за реални бенчове
- ✅ Интегриран с PyO3 за Python bindings

### FFI точки
```rust
// rust_core/src/grammar/ffi.rs
pub struct FfiTokenizer;
pub struct FfiParser;
pub struct FfiOptimizer;
pub struct FfiComputation;
```

### Бенчмаркове
```bash
python benchmarks/rust_vs_python_vm.py
```

## Статус

### Завършени
- ✅ Parser/Optimizer None access safety
- ✅ Std loader/импортирай функционалност
- ✅ Coverage thresholds за критични пътеки
- ✅ FFI точки за Rust интеграция
- ✅ Реални бенчове срещу Python VM

### Следващи стъпки
- ⏳ Пълна имплементация на Rust FFI точки
- ⏳ Интеграция на Rust tokenizer/parser в Python
- ⏳ Performance оптимизации на Rust hot paths
- ⏳ Реални бенчмарк резултати

