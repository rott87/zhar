# Safe VM Режим - Миграционен Път

## Резюме

Успешно е имплементиран инкрементален подход за внедряване на safe VM режим без да се чупи съществуващия код.

## Създадени файлове

1. **`vm/safe_config.py`** - Централизирана конфигурация за safe VM режим
2. **`SAFE_VM_MIGRATION.md`** - Този документ (миграционен път)

## Реализирани компоненти

### 1. SafeVMConfig клас ✅

#### Функционалност
- Централизирана конфигурация за safe VM режим
- Методи: `safe_mode()`, `default_mode()`, `from_env()`, `apply_to_vm()`
- Контролира всички аспекти на безопасността

#### Safe режим активира:
- ✅ Всички VM инварианти и проверки
- ✅ Stack и Frame safety (overflow/underflow protection)
- ✅ Call stack depth limits
- ✅ Type safety проверки
- ✅ Bytecode verification
- ✅ Step limit (1,000,000 стъпки)
- ✅ Memory limit (100 MB)
- ✅ Строг FFI и sandbox режим
- ✅ VM checks режим ("all")

#### Default режим (старо поведение):
- ✅ VM инварианти (винаги активирани)
- ✅ Stack и Frame safety (критични проверки)
- ✅ Call stack depth limits
- ✅ Type safety (активирана)
- ❌ Bytecode verification (не е активирана)
- ❌ Step limit (не е активирана)
- ❌ Memory limit (не е активирана)
- ❌ Строг FFI (не е активиран)
- ❌ Sandbox (не е активиран)
- ✅ VM checks ("default" - само критични)

### 2. CLI Интеграция ✅

#### Опции
- `--safe-vm` - Активира safe режим с всички проверки
- `--unsafe-vm` - Деактивира проверките (за тестове/legacy код)

#### Примерна употреба
```bash
# Safe режим (всички проверки)
zhar run --safe-vm program.zhar

# Default режим (старо поведение)
zhar run program.zhar

# Unsafe режим (за тестове/legacy код)
zhar run --unsafe-vm legacy_program.zhar
```

### 3. Инкрементален подход ✅

#### Фаза 1: Текущо състояние (сега)
- Default режим запазва старото поведение
- Safe режим е опционален чрез `--safe-vm`
- Unsafe режим е наличен за legacy код

#### Фаза 2: Постепенно преминаване (бъдеще)
- Тестовете се пускат и с `--safe-vm`
- Стабилизиране на safe режим
- Документиране на разликите

#### Фаза 3: Safe като default (бъдеще)
- Safe режим става default
- Старо поведение става опционално (`--unsafe-vm`)
- Пълна миграция към safe режим

## Environment Variables

```bash
# Активиране на safe режим
export ZHAR_SAFE_VM=1

# Override на отделни настройки
export ZHAR_STEP_LIMIT=5000000
export ZHAR_MAX_MEMORY_BYTES=200000000
export ZHAR_VM_CHECKS=all
export ZHAR_SANDBOX=1
```

## Миграционен Път

### Стъпка 1: Тестване на safe режим
```bash
# Тестване на програми с safe режим
zhar run --safe-vm test_program.zhar

# Проверка за проблеми
zhar run --safe-vm --vm-trace program.zhar
```

### Стъпка 2: Актуализиране на тестове
```bash
# Добавяне на safe режим в тестовете
pytest --safe-vm tests/

# Проверка за регресии
pytest --safe-vm --unsafe-vm tests/
```

### Стъпка 3: Стабилизиране
- Документиране на разликите
- Поправяне на проблеми
- Оптимизиране на производителността

### Стъпка 4: Преминаване към default
- Safe режим става default
- Старо поведение става опционално
- Пълна миграция

## Сравнение на режимите

| Функция | Default | Safe | Unsafe |
|---------|---------|------|--------|
| VM Invariants | ✅ | ✅ | ✅ |
| Stack Safety | ✅ | ✅ | ✅ |
| Call Stack Limits | ✅ | ✅ | ✅ |
| Type Safety | ✅ | ✅ | ✅ |
| Bytecode Verification | ❌ | ✅ | ❌ |
| Step Limit | ❌ | ✅ | ❌ |
| Memory Limit | ❌ | ✅ | ❌ |
| Strict FFI | ❌ | ✅ | ❌ |
| Sandbox | ❌ | ✅ | ❌ |
| VM Checks | default | all | default |

## Бележки

- Default режимът запазва старото поведение
- Safe режимът може да забави изпълнението
- Unsafe режимът е само за тестове/legacy код
- Всички режими са backward compatible
- Миграцията е постепенна и контролирана

## Препоръки

1. **За нови проекти**: Използвайте `--safe-vm` от началото
2. **За съществуващи проекти**: Тествайте с `--safe-vm` преди миграция
3. **За тестове**: Използвайте `--safe-vm` за по-строги проверки
4. **За legacy код**: Използвайте `--unsafe-vm` ако е необходимо

## Следващи стъпки

1. Тестване на safe режим с реални програми
2. Документиране на разликите
3. Оптимизиране на производителността
4. Постепенно преминаване към safe режим като default

