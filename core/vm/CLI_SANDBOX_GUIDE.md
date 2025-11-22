# CLI Sandbox Опции - Ръководство

## Резюме

Добавени са CLI опции за sandbox режими и безопасност в ЖАР VM.

## CLI Опции

### Sandbox Опции

```bash
# Забрана за файлов достъп
zhar run --no-fs program.zhar

# Забрана за мрежови операции
zhar run --no-net program.zhar

# Пълен sandbox режим (всички забрани + ограничени ресурси)
zhar run --sandbox program.zhar
```

### Step Limit Опции

```bash
# Safe VM режим (по-малък step limit: 1,000,000 стъпки)
zhar run --safe-vm program.zhar

# Без step limit (за доверен код/тестове)
zhar run --no-step-limit program.zhar
```

## Комбиниране на Опции

```bash
# Safe VM с файлов достъп забранен
zhar run --safe-vm --no-fs program.zhar

# Пълен sandbox без step limit (за тестове)
zhar run --sandbox --no-step-limit program.zhar
```

## Environment Variables

CLI опциите могат да се заменят с environment variables:

```bash
# Sandbox режими
export ZHAR_NO_FS=1
export ZHAR_NO_NET=1
export ZHAR_SANDBOX=1

# Step limit
export ZHAR_SAFE_VM=1
export ZHAR_NO_STEP_LIMIT=1

# След това изпълняване без опции
zhar run program.zhar
```

## Примери

### Пример 1: Безопасно изпълнение на непознат код

```bash
# Пълен sandbox режим с safe VM
zhar run --sandbox --safe-vm untrusted_code.zhar
```

### Пример 2: Тестване на код без ограничения

```bash
# Без step limit и без sandbox (за доверен код)
zhar run --no-step-limit trusted_code.zhar
```

### Пример 3: Изпълнение с ограничен файлов достъп

```bash
# Позволява мрежови операции, но забранява файлов достъп
zhar run --no-fs web_scraper.zhar
```

## Интеграция

Всички CLI опции се предават към `run_source()` функцията, която:
1. Създава `SandboxConfig` според опциите
2. Конфигурира VM с sandbox настройки
3. Прилага step limit настройки
4. Изпълнява кода с приложените ограничения

## Бележки

- CLI опциите имат приоритет над environment variables
- `--sandbox` включва всички други sandbox опции
- `--safe-vm` задава step limit на 1,000,000 стъпки
- `--no-step-limit` деактивира step limit напълно

