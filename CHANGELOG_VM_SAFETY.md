# Changelog: VM Безопасност, Детерминизъм и Debug Режими

## Версия: v3.0.0-beta.2

### Дата: Декември 2025

## Резюме на промените

Добавена е пълна система за безопасност и стабилност на VM, включваща:

1. ✅ VM Инварианти и проверки
2. ✅ Безопасен стек и кадри
3. ✅ Типова безопасност
4. ✅ Граници и лимити (step limit, memory limit)
5. ✅ Безопасен FFI и Sandbox режими
6. ✅ Детерминизъм и стабилност
7. ✅ Логване, трасета и debug режими
8. ✅ Инкрементално внедряване (Safe VM режим)

## Нови файлове

### Core VM модули
- `core/vm/invariants.py` - VM инварианти и проверки
- `core/vm/value.py` - Value система с типови тагове
- `core/vm/verifier.py` - Bytecode verifier
- `core/vm/memory_tracker.py` - Memory tracking система
- `core/vm/ffi.py` - Безопасен FFI слой
- `core/vm/deterministic.py` - Детерминистични операции
- `core/vm/safe_config.py` - Safe VM конфигурация

### Документация
- `core/vm/VM_INVARIANTS.md` - Спецификация на VM инварианти
- `core/vm/INVARIANTS_IMPLEMENTATION.md` - Резюме на инварианти
- `core/vm/TYPE_SAFETY_IMPLEMENTATION.md` - Типова безопасност
- `core/vm/LIMITS_IMPLEMENTATION.md` - Граници и лимити
- `core/vm/FFI_IMPLEMENTATION.md` - FFI и Sandbox
- `core/vm/DETERMINISM_IMPLEMENTATION.md` - Детерминизъм и стабилност
- `core/vm/DEBUG_LOGGING_IMPLEMENTATION.md` - Логване и debug режими
- `core/vm/SAFE_VM_MIGRATION.md` - Миграционен път за safe режим
- `core/vm/CLI_SANDBOX_GUIDE.md` - CLI ръководство
- `core/vm/COMPLETE_IMPLEMENTATION_SUMMARY.md` - Пълно резюме
- `core/vm/README_UPDATES_SUMMARY.md` - Резюме на README актуализации

## Модифицирани файлове

### Core модули
- `core/vm.py` - Интеграция на всички нови системи
- `core/exceptions.py` - Разширени VM error типове
- `core/vm/__init__.py` - Експортиране на нови модули

### CLI
- `cli/zhar.py` - Добавени нови CLI опции

## Нови CLI опции

```bash
# Safe VM режим
--safe-vm              # Активира всички проверки, лимити и строг FFI
--unsafe-vm            # Деактивира проверките (за тестове/legacy код)

# Sandbox режими
--no-fs                # Забрана за файлов достъп
--no-net               # Забрана за мрежови операции
--sandbox              # Пълен sandbox режим

# Debug режими
--vm-trace             # Печата IP, opcode, стек преди/след
--vm-checks=all        # Всички assert-и и тежки проверки
```

## Нови Environment Variables

```bash
# Safe VM режим
ZHAR_SAFE_VM=1

# Step limit
ZHAR_STEP_LIMIT=5000000
ZHAR_NO_STEP_LIMIT=1

# Memory limit
ZHAR_MAX_MEMORY_BYTES=100000000

# Sandbox
ZHAR_NO_FS=1
ZHAR_NO_NET=1
ZHAR_SANDBOX=1

# Debug режими
ZHAR_VM_TRACE=1
ZHAR_VM_CHECKS=all

# Детерминизъм
ZHAR_RANDOM_SEED=42
ZHAR_FIXED_TIME=1609459200.0
ZHAR_LOCALE=C
```

## Нови Error типове

- `ZharStackOverflowError` - Stack overflow грешки
- `ZharStackUnderflowError` - Stack underflow грешки
- `ZharTypeMismatchError` - Type mismatch грешки
- `ZharInvalidOpcodeError` - Invalid opcode грешки
- `ZharStepLimitExceededError` - Step limit exceeded грешки
- `ZharCallStackOverflowError` - Call stack overflow грешки
- `ZharMemoryLimitExceededError` - Memory limit exceeded грешки
- `ZharDivisionByZeroError` - Division by zero грешки
- `ZharInvalidIPError` - Invalid instruction pointer грешки

## Обратна съвместимост

Всички промени са backward compatible:
- По подразбиране запазва старото поведение
- Safe режим е опционален чрез `--safe-vm`
- Unsafe режим е наличен за legacy код

## Миграционен път

1. **Фаза 1 (текущо)**: Safe режим е опционален
2. **Фаза 2 (бъдеще)**: Тестовете се пускат и с `--safe-vm`
3. **Фаза 3 (бъдеще)**: Safe режим става default

## Статистика

- Нови модули: 7
- Нови документи: 10
- Нови CLI опции: 7
- Нови environment variables: 12
- Нови error типове: 9
- Добавени редове в README: 144+

