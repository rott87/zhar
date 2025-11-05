<div align="center">

# 🔥 ЖАР (Zhar)

### Модерен програмен език на кирилица

[![Version](https://img.shields.io/badge/version-1.9-blue.svg)](https://git.vi-lab.eu/orion/zhar)
[![Python](https://img.shields.io/badge/python-3.10+-green.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-orange.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-45+-brightgreen.svg)](tests/)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20Windows%20%7C%20macOS-lightgrey.svg)]()
[![Mathematical](https://img.shields.io/badge/ЖАР%201.9-Mathematical-gold.svg)](README_1_9.md)

**[Особености](#-особености) • [Инсталация](#-инсталация) • [Бърз старт](#-бърз-старт) • [Документация](#-документация) • [Roadmap](#-roadmap) • [Принос](#-принос)**

</div>

---

## 🎉 ЖАР 1.9 - Математическа версия! (Ноември 2025)

**ЖАР** достига своята професионална версия с пълна трансформация от минимален прототип към производителен език:

- � **Професионален Error Handling** — Детайлни грешки, stack traces, интелигентни съвети
- � **Модулна система** — `импортирай("математика")`, search paths, module caching  
- ⚡ **VM Оптимизации** — Constant folding, instruction caching, performance profiling
- � **Debug & Profiling** — Интерактивен debugger, breakpoints, профилиращи доклади
- 🌉 **Стабилизирани Bridges** — Унифициран интерфейс, rate limiting, security sandbox
- 📚 **Разширена Standard Library** — 6 модула (математика, низове, структури, тестове, мрежа, regex)

**Статистики**: 33 нови файла, 6,700+ нови реда код, 45+ тестове, 100% готов за професионално използване
**Документация**: [README_1_8.md](README_1_8.md) | [UPGRADE_1_7_TO_1_8.md](UPGRADE_1_7_TO_1_8.md)

---

## �📖 За проекта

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
- **Оптимизиран VM**: Стеков компилатор с 8 нови opcodes за Sprint 3
- **Garbage Collection**: Референтно броене с детекция на цикли
- **🆕 Индексация и срезове**: Пълна поддръжка за `[i]`, `[start:end:step]`, отрицателни индекси
- **🆕 Итерация**: `за променлива в обект end` синтаксис с iterator stack
- **🆕 Стандартна библиотека**: 25+ функции в модули time/, io/files/, crypto/, formats/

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
## Инсталация

```bash
# Clone на професионалната версия
git clone https://github.com/your-zhar-repo.git
cd zhar

# Инсталация на зависимостите  
pip install -e .

# Проверка на инсталация (ЖАР 1.8)
python -m cli.zhar --version  
# ЖАР професионална версия 1.8

# Стартиране на REPL с модули
python -m cli.zhar
> импортирай("математика")
> импортирай("тестове")

# Debug режим
python -m cli.zhar debug --breakpoint program.zhar:15 program.zhar

# Профилиране на производителност
python -m cli.zhar profile program.zhar
```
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
zhar examples/basic/hello.zhar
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

### ЖАР 1.8: Професионални възможности

```zhar
// 🆕 Модулна система
нека мат = импортирай("математика")
нека стр = импортирай("структури") 
нека тест = импортирай("тестове")

// Математически модул
Печат("Факториел 5:", мат.Факториел(5))     // 120
Печат("Фибоначи 10:", мат.Фибоначи(10))     // 55
Печат("НОД(48,18):", мат.НОД(48, 18))       // 6

// Структури от данни
нека стек = стр.НовСтек()
стек.натисни("елемент1")
стек.натисни("елемент2")
Печат("Върх на стека:", стек.върх())
Печат("Изскачаме:", стек.изскочи())

нека опашка = стр.НоваОпашка()
опашка.добави("задача1")
опашка.добави("задача2")
докато не опашка.празна()
    нека задача = опашка.вземи()
    Печат("Обработвам:", задача)
край

// Unit Testing Framework
тест.НовТест("Тест на математиката", функция()
    тест.УтвърдиРавно(мат.Факториел(5), 120)
    тест.УтвърдиВярно(мат.ПростоЛи(7))
    тест.УтвърдиНеВярно(мат.ПростоЛи(8))
крайфункция)

тест.НовТест("Тест на структурите", функция()
    нека тест_стек = стр.НовСтек()
    тест_стек.натисни("тест")
    тест.УтвърдиРавно(тест_стек.размер(), 1)
крайфункция)

тест.ИзпълниТестове()

// 🆕 Professional Error Handling
опитай
    нека резултат = мат.Факториел(-5)  // ГрешкаСтойност
хвани грешка
    Печат("Грешка:", грешка.съобщение)
    Печат("Тип:", грешка.тип)
    Печат("Позиция:", грешка.файл + ":" + грешка.ред)
край

// 🆕 Performance Profiling
ВключиПрофилиране()

// ... твой код тук ...

нека доклад = ПрофилиращДоклад()
Печат(доклад)

// 🆕 Debug режим (CLI)
// zhar debug -b program.zhar:15 program.zhar
// (zhar-debug) l          # показва код
// (zhar-debug) p variable # принтира променлива  
// (zhar-debug) n          # next line
// (zhar-debug) c          # continue
```

## Архитектура на ЖАР 1.8

### Професионални компоненти:

- **Лексер & Parser** - Анализ с подробни диагностики  
- **Compiler & VM** - Оптимизирана компилация и изпълнение
- **Error System** - Професионална система за грешки (ZharException)
- **Module System** - Модулна архитектура с `импортирай()` функция  
- **Debugger** - Интерактивен дебъгер със breakpoint-и
- **Profiler** - Анализ на производителността в реално време
- **Bridge System** - Интеграция с Python/Ruby/PHP
- **Standard Library** - 6 стандартни модула

### Файлова структура v1.8:
```
zhar/
├── core/                 # Core engine с професионални възможности
│   ├── exceptions.py     # Система за грешки
│   ├── modules.py        # Модулна система  
│   ├── optimizer.py      # VM оптимизации
│   ├── debugger.py       # Интерактивен дебъгер
│   └── bridges/          # Мостова система
├── std/                  # Стандартна библиотека (6 модула)
│   ├── математика.zhar   # Математически функции
│   ├── структури.zhar    # Структури от данни
│   └── тестове.zhar      # Testing framework
├── examples/             # 4 демо програми
├── tests/                # 45+ професионални теста  
└── docs/                 # Пълна документация
```

---

## 📚 Документация

## 📚 Документация

### Спецификации

- **[SPEC.md](docs/SPEC.md)** — Граматика, типове, области на видимост, модули
- **🆕 [SPRINT3.md](docs/SPRINT3.md)** — Sprint 3 документация: индексация, итерация, stdlib, exceptions
- **[VM Инструкции](docs/vm/INSTR.md)** — Байткод спецификация и opcodes (обновено с нови opcodes)
- **[Стандартна библиотека](std/README.md)** — Пълен обзор на std/ (разширена с нови модули)
- **[Builtins](docs/std/BUILTINS.md)** — VM вградени функции
- **[FFI мостове](docs/BRIDGES.md)** — Python/Ruby/PHP интеграция

### Пакетен мениджър

- **[ZPM Ръководство](docs/zpm/README.md)** — Команди, формати, workflow

### Вътрешна архитектура

- **[Структура на std/](docs/std/STRUCTURE.md)** — Организация на библиотеката
- **[Миграция](docs/std/MIGRATION.md)** — История на унификацията

---

## 🗺️ Roadmap

### ✅ v1.8 (Завършен — Професионална версия)

- [x] **Професионален Error Handling**: ZharException hierarchy, ErrorHandler с debug режим, stack traces
- [x] **Модулна система**: ModuleLoader, `импортирай()` функция, module caching, search paths  
- [x] **VM Оптимизации**: BytecodeOptimizer, constant folding, instruction caching, ProfileData
- [x] **Debug & Profiling**: Интерактивен Debugger, breakpoints, watch expressions, performance профилер
- [x] **Bridge стабилизация**: BaseBridge архитектура, rate limiting, timeout защити, security sandbox
- [x] **Standard Library**: 6 модула (математика, низове, структури, тестове, мрежа, regex)
- [x] **Demo програми**: 4 демонстрационни файла показващи всички 1.8 възможности  
- [x] **Comprehensive Test Suite**: 45+ теста покриващи всички нови компоненти

### 🚧 v1.9 (Q1 2026 — Advanced Features)

#### Разширени Language Features

- [ ] **Classes и Objects**: Обектно-ориентирано програмиране с наследяване
- [ ] **Closures и Higher-order functions**: Функции първи клас, lambda изрази
- [ ] **Pattern Matching**: Съвпадение на шаблони и деструктуриране
- [ ] **Async/Await**: Асинхронно програмиране с корутини
- [ ] **Generics**: Типова параметризация и полиморфизъм

#### Разширения на stdlib

- [ ] **Функции първи клас**: Дефиниция, затваряне (closures), `функция Име(параметри) { ... }`
- [ ] **Области на видимост**: Лексикална област, вложени функции
- [ ] **Модулна система**: `импортирай std/math/Математика`, резолюция на пътища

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

### 🔮 v2.0.0 (Q2 2026 — Performance & Optimization)

- [ ] **JIT компилация**: LLVM backend за критични пътища
- [ ] **Паралелизъм**: Native нишки, работен басейн
- [ ] **Incremental GC**: Низко latency сборщик на боклук
- [ ] **Оптимизации на VM**: Inline caching, type speculation
- [ ] **Profiler**: CPU/memory профилиране

### 🌟 v2.1.0 (Q3 2026 — Ecosystem & Tooling)

- [ ] **ZPM регистър**: Централизиран пакетен индекс (self-hosted)
- [ ] **Web playground**: Browser-based IDE за ЖАР
- [ ] **VS Code разширение**: Пълна поддръжка с LSP
- [ ] **Документация**: Интерактивен учебник, API референции
- [ ] **Общност**: Форуми, Discord, примерни проекти

### 📊 v3.0.0 (Q4 2026 — Enterprise Ready)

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
├── examples/               # Примерни програми и тестове
│   ├── basic/              # Основни примери и Hello World
│   ├── bridges/            # Bridge примери и Sprint 4 тестове
│   ├── tests/              # Функционални тестове
│   └── advanced/           # Напреднали примери
├── docs/                   # Документация
│   ├── SPEC.md             # Езикова спецификация
│   ├── SPRINT3.md          # Sprint 3 документация (NEW!)
│   ├── vm/INSTR.md         # VM инструкции
│   ├── std/                # stdlib документация
│   └── zpm/                # zpm ръководство
├── zharlibs/               # Vendored зависимости (не се комитва)
├── pyproject.toml          # Python packaging
├── pytest.ini              # Test configuration
└── README.md               # Този файл
```

---

## 🧪 Тестване (ЖАР 1.8)

**Професионален Test Suite** - 45+ теста покриващи всички нови компоненти:

```bash  
# Всички тестове (45+ tests)
pytest                                    # 44/45 passed ✅

# Специфични групи тестове
pytest tests/test_stdlib_1_8.py          # Standard library (20 тестa)
pytest tests/test_modules_basic.py       # Module system (15 тестa) 
pytest tests/test_performance_basic.py   # Performance (10 тестa)
pytest tests/test_debugger_basic.py      # Debugger (5 тестa)

# Тестове с подробности
pytest -v --tb=short

# Test покритие
pytest --cov=core --cov=cli --cov-report=term-missing

# ЖАР 1.8 Demo програми като тестове  
python cli/zhar.py examples/module_demo.zhar      # Модули
python cli/zhar.py examples/error_demo.zhar       # Error handling
python cli/zhar.py examples/debug_demo.zhar       # Debug features  
python cli/zhar.py examples/performance_demo.zhar # Performance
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

- **Gitea**: [git.vi-lab.eu/orion/zhar](https://git.vi-lab.eu/orion/zhar)
- **Email**: rott@mail.bg
- **Discord**: [ЖАР Community](#) https://discord.gg/Y4k4BdDu
- **Twitter**: [@zhar_lang](#)  (в процес)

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

Използвайте готовия пример:
```bash
zhar examples/basic/hello.zhar
```
Очаквано: `Здравей, ЖАР!` в конзолата.

Или създайте нов файл:
```zhar
Печат("Здравей, ЖАР!")
```

Алтернатива без инсталиран скрипт:
```bash
python -m cli.zhar examples/basic/hello.zhar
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
zhar examples/basic/hello.zhar
```
