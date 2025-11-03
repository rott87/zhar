<div align="center">

# 🔥 ЖАР (Zhar)

### Модерен програмен език на кирилица

[![Version](https://img.shields.io/badge/version-0.2.0--alpha-blue.svg)](https://github.com/yourusername/zhar)
[![Python](https://img.shields.io/badge/python-3.10+-green.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-orange.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)](tests/)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20Windows%20%7C%20macOS-lightgrey.svg)]()

**[Особености](#-особености) • [Инсталация](#-инсталация) • [Бърз старт](#-бърз-старт) • [Документация](#-документация) • [Roadmap](#-roadmap) • [Принос](#-принос)**

</div>

---

## 📖 За проекта

**ЖАР** е експериментален програмен език с пълна поддръжка на **българска кирилица** за ключови думи, функции и идентификатори. Проектът цели да създаде модерна, типово-безопасна и лесна за учене платформа за програмиране на роден език.

### 🎯 Философия

- **🇧🇬 Роден език първи** — Програмирай на български без компромиси
- **🔒 Типова безопасност** — Опционална строга проверка на типовете
- **⚡ Производителност** — Байткод VM с оптимизации
- **🌉 Съвместимост** — FFI мостове към Python, Ruby, PHP
- **📦 Пакетен мениджър** — Вграден `zpm` за зависимости
- **📚 Богата stdlib** — Унифицирана стандартна библиотека

---

## ✨ Особености

## ✨ Особености

### 🚀 Компилатор и Runtime

- **Двоен режим**: AST интерпретатор за бързо прототипиране + байткод VM за продукция
- **Pratt parser**: Елегантна граматика с интуитивен приоритет на операторите
- **Оптимизиран VM**: Стеков компилатор с tail-call оптимизации (планирани)
- **Garbage Collection**: Референтно броене с детекция на цикли

### 🌐 FFI мостове

Директна интеграция с други езици:

```zhar
// Python
резултат = PythonВикай("math.sqrt", 16)  // 4.0

// Ruby
текст = RubyВикай("'hello'.upcase")      // "HELLO"

// PHP
обработен = PHPВикай("strtoupper", "жар")  // "ЖАР"
```

### 📦 Пакетен мениджър (zpm)

```bash
# Инициализация на проект
zhar pkg init

# Добавяне на зависимост
zhar pkg add math=std/math/Математика.zhar

# Заключване на версии
zhar pkg lock

# Vendoring (offline-ready)
zhar pkg vendor
```

### 🔍 Типова система (v3)

```zhar
// Опционална типова проверка
zhar check --strict-types мойфайл.zhar

// Семантична валидация
zhar check --warnings мойфайл.zhar
```

### 🛠️ CLI инструменти

```bash
zhar run програма.zhar          # Изпълнение
zhar repl                        # Интерактивна конзола
zhar compile -o изход програма   # Компилация до байткод
zhar fmt програма.zhar           # Форматиране
zhar test tests/                 # Тестове
zhar doc std/math                # Документация
```

---

## 🚀 Инсталация

### Изисквания

- Python ≥ 3.10
- pip ≥ 22.0
- Git (опционално)

### Бърза инсталация

```bash
# Клониране на репото
git clone https://github.com/yourusername/zhar.git
cd zhar

# Виртуална среда
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\Activate.ps1  # Windows PowerShell

# Инсталация (editable)
pip install -e .
```

### Проверка

```bash
zhar --version
zhar --help
```

---

## 🎓 Бърз старт

### Hello World

```zhar
Печат("Здравей, свят!")
```

```bash
zhar hello.zhar
```

### Променливи и операции

```zhar
// Аритметика
x = 10
y = 20
сума = x + y
Печат("Сумата е:", сума)

// Низове
име = "ЖАР"
поздрав = "Добре дошли в " + име
Печат(поздрав)

// Списъци
числа = [1, 2, 3, 4, 5]
Печат("Дължина:", Дължина(числа))
Печат("Първи:", числа[0])
```

### Условия и цикли

```zhar
// Условие
възраст = 18
ако възраст >= 18 {
    Печат("Пълнолетен")
} иначе {
    Печат("Непълнолетен")
}

// Цикъл
брояч = 0
докато брояч < 5 {
    Печат("Стойност:", брояч)
    брояч = брояч + 1
}
```

### Функции

```zhar
функция Удвои(x) {
    връщай x * 2
}

резултат = Удвои(21)
Печат(резултат)  // 42
```

### Използване на стандартната библиотека

```zhar
// Математика
корен = Корен(16)           // 4.0
степен = Степен(2, 10)      // 1024

// Низове
текст = "жар"
главни = ГорниБукви(текст)  // "ЖАР"
обърнат = Обръщане(текст)   // "раж"

// Списъци
числа = [3, 1, 4, 1, 5, 9]
сортирани = Сортирай(числа)  // [1, 1, 3, 4, 5, 9]
уникални = Уникални(числа)   // [3, 1, 4, 5, 9]
```

---

## 📚 Документация

## 📚 Документация

### Спецификации

- **[SPEC.md](docs/SPEC.md)** — Граматика, типове, области на видимост, модули
- **[VM Инструкции](docs/vm/INSTR.md)** — Байткод спецификация и opcodes
- **[Стандартна библиотека](std/README.md)** — Пълен обзор на std/
- **[Builtins](docs/std/BUILTINS.md)** — VM вградени функции
- **[FFI мостове](docs/BRIDGES.md)** — Python/Ruby/PHP интеграция

### Пакетен мениджър

- **[ZPM Ръководство](docs/zpm/README.md)** — Команди, формати, workflow

### Вътрешна архитектура

- **[Структура на std/](docs/std/STRUCTURE.md)** — Организация на библиотеката
- **[Миграция](docs/std/MIGRATION.md)** — История на унификацията

---

## 🗺️ Roadmap

### ✅ v0.2.0 (Текуща — Стабилизация)

- [x] Байткод компилатор и VM
- [x] AST интерпретатор с FFI мостове
- [x] CLI с 8+ подкоманди (`run`, `repl`, `compile`, `check`, `fmt`, `test`, `doc`, `pkg`)
- [x] Унифицирана стандартна библиотека (49 модула, 13 категории)
- [x] Пакетен мениджър zpm (init/add/lock/vendor)
- [x] Семантична и типова проверка (скелети)
- [x] 35+ автоматизирани теста

### 🚧 v0.3.0 (Q1 2026 — Езикови функции)

#### Ядро

- [ ] **Функции първи клас**: Дефиниция, затваряне (closures), `функция Име(параметри) { ... }`
- [ ] **Области на видимост**: Лексикална област, вложени функции
- [ ] **Модулна система**: `импортирай std/math/Математика`, резолюция на пътища
- [ ] **Обработка на грешки**: `опитай ... хвани ... накрая`
- [ ] **Декоратори**: `@проверка`, `@кеш` за метапрограмиране

#### Типова система

- [ ] **Пълна типова проверка**: Унификация, извод на типове
- [ ] **Обобщени типове** (generics): `Списък<T>`, `Речник<K, V>`
- [ ] **Union/Optional типове**: `може(String | None)`
- [ ] **Типови анотации**: `функция Събери(a: Число, b: Число) -> Число`

#### Стандартна библиотека

- [ ] **std/io/**: Файлове, потоци, сериализация (JSON/TOML/YAML)
- [ ] **std/net/**: HTTP клиент, TCP/UDP сокети
- [ ] **std/async/**: Асинхронно изпълнение, корутини
- [ ] **std/testing/**: Фреймуърк за unit testing

#### CLI и инструменти

- [ ] **LSP сървър**: Autocomplete, go-to-definition, diagnostics
- [ ] **Debugger**: Breakpoints, step execution, watch
- [ ] **REPL подобрения**: Multi-line, history, синтактично подчертаване

### 🔮 v0.4.0 (Q2 2026 — Оптимизации)

- [ ] **JIT компилация**: LLVM backend за критични пътища
- [ ] **Паралелизъм**: Native нишки, работен басейн
- [ ] **Incremental GC**: Низко latency сборщик на боклук
- [ ] **Оптимизации на VM**: Inline caching, type speculation
- [ ] **Profiler**: CPU/memory профилиране

### 🌟 v0.5.0 (Q3 2026 — Екосистема)

- [ ] **ZPM регистър**: Централизиран пакетен индекс (self-hosted)
- [ ] **Web playground**: Browser-based IDE за ЖАР
- [ ] **VS Code разширение**: Пълна поддръжка с LSP
- [ ] **Документация**: Интерактивен учебник, API референции
- [ ] **Общност**: Форуми, Discord, примерни проекти

### 📊 v1.0.0 (Q4 2026 — Production Ready)

- [ ] **Стабилна спецификация**: Замразена граматика и типова система
- [ ] **100% test coverage**: Пълно покритие на критични пътища
- [ ] **Бенчмаркове**: Сравнения с Python, Ruby, Lua
- [ ] **Миграционни инструменти**: От Python/Ruby към ЖАР
- [ ] **Long-term support**: SemVer, обратна съвместимост

---

## 🏗️ Структура на проекта

```
zhar/
├── cli/                    # CLI входна точка
│   └── zhar.py             # Главен executable (run/repl/compile/check/fmt/test/doc/pkg)
├── core/                   # Компилатор и runtime
│   ├── syntax/             # Lexer, Parser, AST
│   ├── compiler_bc.py      # Байткод компилатор
│   ├── vm.py               # Виртуална машина
│   ├── semantic.py         # Семантична проверка
│   ├── typecheck_v3.py     # Типова проверка
│   ├── bridges/            # FFI мостове (Python/Ruby/PHP)
│   └── runtime/            # Loader, executor, builtins
├── std/                    # Стандартна библиотека (49 модула)
│   ├── core/               # Базови типове
│   ├── math/               # Математика
│   ├── strings/            # Низове
│   ├── collections/        # Структури от данни
│   ├── time/               # Време
│   ├── async/              # Асинхронност
│   ├── system/             # Системни
│   ├── errors/             # Грешки
│   └── bridges/            # FFI модули
├── tests/                  # Автоматизирани тестове
├── examples/               # Примерни програми
├── docs/                   # Документация
│   ├── SPEC.md             # Езикова спецификация
│   ├── vm/INSTR.md         # VM инструкции
│   ├── std/                # stdlib документация
│   └── zpm/                # zpm ръководство
├── zharlibs/               # Vendored зависимости (не се комитва)
├── pyproject.toml          # Python packaging
├── pytest.ini              # Test configuration
└── README.md               # Този файл
```

---

## 🧪 Тестване

```bash
# Всички тестове
pytest

# С покритие
pytest --cov=core --cov=cli

# Бързи smoke тестове
pytest -k smoke

# Специфичен модул
pytest tests/test_vm.py

# Примери като тестове
pytest tests/test_examples.py
```

---

## 🤝 Принос

Приемаме вноски! Ето как можете да помогнете:

### 1. Докладване на бъгове

Отворете [issue](https://github.com/yourusername/zhar/issues) с:
- Описание на проблема
- Стъпки за възпроизвеждане
- Очаквано vs. реално поведение
- Среда (OS, Python версия)

### 2. Предлагане на функции

Създайте [feature request](https://github.com/yourusername/zhar/issues/new?template=feature_request.md) с:
- Мотивация и use case
- Предложен синтаксис/API
- Алтернативи, които сте разгледали

### 3. Код принос

```bash
# Fork и clone
git clone https://github.com/yourusername/zhar.git
cd zhar

# Нов клон за вашата функция
git checkout -b feature/my-feature

# Промени, тестове, commit
git add .
git commit -m "feat: добави нова функция X"

# Push и pull request
git push origin feature/my-feature
```

**Стандарти:**
- Следвайте [PEP 8](https://peps.python.org/pep-0008/) за Python код
- Добавяйте тестове за нова функционалност
- Обновявайте документацията
- Пишете ясни commit съобщения ([Conventional Commits](https://www.conventionalcommits.org/))

### 4. Документация

- Подобрения в `docs/`
- Примери в `examples/`
- Коментари и docstrings

### 5. Преводи

- Помощ с английски преводи
- Локализация на съобщения за грешки

---

## 🙏 Благодарности

- Вдъхновение от **Python**, **Ruby**, **Lua**, **Elixir**
- Pratt parsing от **Top Down Operator Precedence** (Vaughan Pratt)
- Байткод VM дизайн от **Crafting Interpreters** (Robert Nystrom)
- Общността на **Bulgarian Developers**

---

## 📄 Лиценз

Този проект е под лиценз **MIT**. Виж [LICENSE](LICENSE) файла за детайли.

```
MIT License

Copyright (c) 2025 Живко Георгиев

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

## 📞 Контакти

- **GitHub**: [github.com/yourusername/zhar](https://github.com/yourusername/zhar)
- **Email**: your.email@example.com
- **Discord**: [ЖАР Community](#) (в процес)
- **Twitter**: [@zhar_lang](#)

---

## 🌟 Подкрепа

Ако ви харесва проектът:

- ⭐ Star на GitHub
- 🐦 Споделете в социални мрежи
- 📝 Пишете за ЖАР в блогове/статии
- 💬 Присъединете се към общността
- 🤝 Станете contributor

---

<div align="center">

**Изграден с ❤️ за българската програмистка общност**

[⬆ Обратно нагоре](#-жар-zhar)

</div>

---

## Подготовка на средата

### Проверка на Python
```bash
python3 --version      # Linux / macOS
python --version       # Windows (PowerShell)
```

### Създаване на изолирана среда (препоръчително)

**Linux**
```bash
cd /път/към/източника/на/zhar
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip wheel
```

**Windows (PowerShell)**
```powershell
cd C:\path	o\zhar
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip wheel
```
> При проблем с активиране на venv в PowerShell:  
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (администратор), после нов прозорец.

---

## Инсталация (editable режим)

Editable режимът позволява промените по изходния код да се отразяват веднага.

**От локален източник**
```bash
# Linux и Windows (след активиране на venv)
pip install -e .
```

**Директно от Git (пример)**
```bash
pip install -e "git+https://<вашия-репо-URL>#egg=zhar"
```
> Заменете `<вашия-репо-URL>` с реалния адрес на GitLab/Forgejo репозиторий.

---

## Бърз тест (Hello, ЖАР!)

Създайте файл `hello.zhar`:
```zhar
Печат("Здравей, ЖАР!")
```

Стартирайте:
```bash
zhar hello.zhar
```
Очаквано: `Здравей, ЖАР!` в конзолата.

Алтернатива без инсталиран скрипт:
```bash
python -m cli.zhar hello.zhar
```

---

## Linux: детайли

**Debian/Ubuntu**
```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
```

**Fedora/RHEL**
```bash
sudo dnf install -y python3 python3-pip python3-virtualenv
```

**PATH**
При активирано venv командата `zhar` е достъпна. За `--user` инсталация:
добавете `~/.local/bin` към `PATH`.

**UTF-8 локал**
За коректна кирилица: `export LC_ALL=bg_BG.UTF-8` и `export LANG=bg_BG.UTF-8` (ако локалите са налични).

---

## Windows: детайли

**Инструменти**
- Python от https://www.python.org/ (маркирайте „Add Python to PATH“).
- PowerShell / Windows Terminal.

**Кодировка на конзолата**
```powershell
chcp 65001
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::UTF8
```

**Стартиране**
```powershell
.venv\Scripts\Activate.ps1
zhar .\hello.zhar
```

---

## Структура на проекта

```
zhar/
  pyproject.toml
  README.md
  cli/
    __init__.py
    zhar.py
  core/
    __init__.py
    ...
  objects/
    __init__.py
    int.py
    str.py
    list.py
    dict.py
    function.py
    exception.py
  std/
    __init__.py
    # стандартни *.zhar модули
  tool/
    __init__.py
```

Минимален `pyproject.toml`:
```toml
[project]
name = "zhar"
version = "0.1.0"
description = "ЖАР — български програмен език (ядро + CLI)"
readme = "README.md"
requires-python = ">=3.10"
authors = [{ name = "Живко Георгиев" }]
license = { text = "MIT" }

[project.scripts]
zhar = "cli.zhar:main"

[tool.setuptools]
packages = ["core", "core.runtime", "core.syntax", "objects", "std", "tool", "cli"]

[tool.setuptools.package-data]
std = ["**/*.zhar"]
```

---

## Чести грешки

- **`command not found: zhar` / `zhar: not recognized`**  
  Активирайте venv или добавете `.venv/bin` (Linux) / `.venv\Scripts` (Windows) към `PATH`.

- **`ModuleNotFoundError: No module named 'core'`**  
  Уверете се, че сте в корена на проекта и `pip install -e .` е минал успешно. Прегледайте `[tool.setuptools].packages`.

- **Кодировъчни артефакти (кирилица)**  
  Настройте UTF‑8 (виж разделите Linux и Windows).

- **`Permission denied` (Linux)**  
  Използвайте venv или `pip install --user -e .`.

- **PowerShell – активиране на venv**  
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (после нов прозорец).

---

## Деинсталация / преинсталация
```bash
pip uninstall zhar
# преинсталация
pip uninstall -y zhar && pip install -e .
```

---

## Проверка и диагностика
```bash
zhar --version     # ако е имплементирано
python -c "import sys; print(sys.executable)"
pip show zhar
pip list | grep zhar
```

---

## Следващи стъпки
- Добавете примери в `examples/` и smoke-тест: `zhar examples/hello.zhar`.
- Настройте `pre-commit` hooks (напр. `ruff`, `black`).
- Добавете CI (GitLab CI/Forgejo Actions) за `pip install -e .` + тестове.
- Поддържайте `CHANGELOG.md` и актуален `README.md`.

---

## Лиценз
Този проект е под лиценз **MIT** (вижте файла `LICENSE`).

## Бърз старт (editable)
```bash
pip uninstall -y zhar || true
pip install -e .
printf 'Печат("Здравей, ЖАР!")\n' > examples/hello.zhar
zhar examples/hello.zhar
```
