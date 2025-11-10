# Бърз старт с ЖАР

Бързо ръководство за инсталация и първи стъпки с ЖАР.

## Инсталация

### Системни изисквания

- **Python**: 3.10+ (препоръчва се 3.11+)
- **RAM**: 512MB минимум, 2GB препоръчва се
- **Диск**: 100MB за базовата инсталация
- **OS**: Linux, macOS, Windows (WSL препоръчва се за Windows)

### Бърза инсталация

```bash
# Клониране
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# Python среда
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Инсталация
pip install -e .[dev]

# Проверка
python cli/zhar.py --version
# ЖАР 2.1.0
```

### Опционални зависимости

```bash
# За Rust core (PyO3/C-ABI)
pip install -e .[rust]
cd rust_core
maturin develop --release --features python-bindings

# За performance profiling
pip install -e .[performance]

# За development
pip install -e .[dev]
```

## Първи стъпки

### Hello World

```zhar
печат "Здравей, свят!"
```

```bash
# Създаване на файл
cat > hello.zhar <<'EOF'
печат "Здравей, свят!"
EOF

# Изпълнение
python cli/zhar.py hello.zhar
```

### REPL (Интерактивен режим)

```bash
python cli/zhar.py repl
```

```zhar
» печат "ЖАР е готов!"
ЖАР е готов!
» нека x = 42
» печат x
42
» 
```

### Първа програма

```zhar
# hello.zhar
нека име = "ЖАР"
печат "Добре дошли в", име

нека числа = [1, 2, 3, 4, 5]
за число в числа
    печат число
край
```

## CLI инструменти

```bash
# Изпълнение
zhar run програма.zhar

# REPL
zhar repl

# Компилация до байткод
zhar compile -o изход програма.zhar

# Форматиране
zhar fmt програма.zhar

# Синтактична проверка
zhar check програма.zhar

# Тестове
zhar test tests/

# Документация
zhar doc std/math
```

## Пакетен мениджър (zpm)

```bash
# Инициализация на проект
zhar pkg init

# Добавяне на зависимост
zhar pkg add математика@latest

# Инсталация
zhar pkg install

# Заключване на версии
zhar pkg lock

# Vendoring (offline-ready)
zhar pkg vendor
```

## Следващи стъпки

1. **[Първи стъпки Tutorial](tutorials/ПЪРВИ_СТЪПКИ.md)** - 15-минутно обучение
2. **[Примери](EXAMPLES.md)** - Пълна колекция от примери
3. **[Езикова спецификация](SPEC.md)** - Граматика и типове
4. **[FFI мостове](BRIDGES.md)** - Python, Ruby, PHP интеграция
5. **[Rust Core Build](RUST_BUILD.md)** - Rust backend документация

## Troubleshooting

### Проблем: `command not found: zhar`

**Решение:**
```bash
# Активирай venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Или инсталирай глобално
pip install -e .
```

### Проблем: Кодировъчни артефакти (кирилица)

**Решение:**
```bash
# Linux/Mac
export LC_ALL=bg_BG.UTF-8
export LANG=bg_BG.UTF-8

# Windows PowerShell
chcp 65001
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::UTF8
```

### Проблем: `ModuleNotFoundError: No module named 'core'`

**Решение:**
```bash
# Уверете се, че сте в корена на проекта
cd /път/към/zhar

# Преинсталирай
pip uninstall -y zhar
pip install -e .
```

## Повече информация

- **[README](../README.md)** - Главно описание
- **[Документация](README.md)** - Пълна документация
- **[Contributing](../CONTRIBUTING.md)** - Как да допринесеш

