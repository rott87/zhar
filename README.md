<!--
  Modern, minimal README for ЖАР (Bulgarian)
  Focus: clear, scannable, and actionable for new visitors.
-->

# 🇧🇬 ЖАР (Zhar)

![MIT](https://img.shields.io/badge/license-MIT-brightgreen)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![CI](https://git.vi-lab.eu/orion/zhar/-/badges/main/pipeline.svg)
![Coverage](https://git.vi-lab.eu/orion/zhar/-/badges/main/coverage.svg)
![Version](https://img.shields.io/static/v1?label=version&message=2.1.0&color=blue)

**ЖАР** е модерен експериментален програмен език с акцент върху писането на код на български език. Подходящ е за обучение, прототипиране и интеграция с native backends и FFI мостове.

## Бърз преглед

- Пълна поддръжка на български ключови думи и идентификатори
- Байткод VM и AST интерпретатор за бързо и ефективно изпълнение
- FFI мостове: Python, Ruby, PHP; native backends: C++ / Go / Rust
- CLI, REPL, formatter, пакетен мениджър `zpm` и тестова инфраструктура

## Как работи

Кратко описание на основния pipeline на езика (опростено):

```
Изходен код (.zhar)
        ↓
      Лексер
        ↓
      Парсер
        ↓
       AST
        ↓
  Семантика / Typecheck
        ↓
   Компилатор → Байткод (.zbc)
        ↓
       VM / Изпълнение
```

![Архитектура на ЖАР](docs/architecture.svg)

Кратко пояснение:
- **Лексер**: превръща символите в токени и прилага базова валидация
- **Парсер**: изгражда дървото на синтактичната структура (AST)
- **Семантичен етап**: проверка на обхвати, типове и връзки между идентификатори
- **Компилатор**: превръща AST в оптимизиран байткод за VM
- **VM**: изпълнява байткода (stack-based), управлява временни структури и интеграции с native backends

## Бърз старт

1. Клонирай репото и създай виртуална среда:

```bash
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

2. Изпълни пример (hello):

```bash
python cli/zhar.py examples/basic/hello.zhar
# или, след инсталация
zhar examples/basic/hello.zhar
```

Примерна програма (`examples/basic/hello.zhar`):

```zhar
печат "Здравей, свят!"
```

## Структура (скелет)

- `cli/` — команден интерфейс (run/repl/compile/check/fmt/test/doc/pkg)
- `core/` — лексер, парсер, компилатор, VM, мостове и native backends
- `std/` — стандартна библиотека
- `examples/`, `tests/`, `docs/`, `web/` — ресурси и tooling
- `rust_core/` — Rust-powered core с високопроизводителни оптимизации

За повече детайли виж `pyproject.toml`, `CHANGELOG.md` и `docs/`.

## Как да допринесеш

1. Форкни и създай клон
2. Добави тестове и документация за промяната
3. Следвай кодирането и форматните правила (`black`, `ruff`)
4. Изпрати Merge Request

Повече в `CONTRIBUTING.md`.

## Лиценз

Проектът е под MIT лиценз — виж `LICENSE`.

## Контакти

- Имейл: zhar@vi-lab.eu
- Проект: https://git.vi-lab.eu/orion/zhar

---

## Natural Language Operators

```zhar
# Arithmetic operations
нека сума = число_едно плюс число_две
нека произведение = основа умножено_по височина
нека разлика = голямо_число минус малко_число

# Logical comparisons
нека по_голямо = стойност_а по_голямо_от стойност_б
нека по_малко = x по_малко_от y
нека равни = a равно_на b
```

## Boolean Constants

```zhar
нека вярно_условие = истина
нека грешно_условие = лъжа

когато вярно_условие тогава
    покажи "това ще се изпълни"
край
```

**Supported Functions:** `покажи`, `нека`, `когато`, `тогава`, `иначе`, `край`, `процедура`, `връщай`

**Unicode Symbols:** π, ℯ, ≡, ≠, ≤, ≥, ∧, ∨

**Natural Language Operators:** `плюс`, `минус`, `умножено_по`, `по_голямо_от`, `по_малко_от`, `равно_на`

---

<div align="center">

## За проекта

</div>

> **ЖАР** е модерен програмен език с пълна поддръжка на **българска кирилица** за ключови думи, функции и идентификатори. Проектът цели да създаде модерна, типово-безопасна и лесна за учене платформа за програмиране на роден език.

<div align="center">

### Основни принципи

</div>

<table>
<tr>
<td align="center" width="50%">

#### **Роден език първи**
Програмирай на български без компромиси
```zhar
нека име = "Георги"
ако име == "Георги" то
    печат "Здравей!"
край
```

#### **Производителност**
Байткод VM с оптимизации
```bash
$ zhar compile програма.zhar
$ zhar run програма.zbc  # Бързо изпълнение
```

#### **Пакетен мениджър**
Вграден `zpm` за зависимости
```bash
zhar pkg add математика@latest
zhar pkg install
```

</td>
<td align="center" width="50%">

#### **Типова безопасност**
Опционална строга проверка на типовете
```zhar
функция сбор(а: число, б: число) -> число
    връщай а + б
край
```

#### **Съвместимост**
FFI мостове към Python, Ruby, PHP
```zhar
резултат = PythonВикай("math.sqrt", 16)
текст = RubyВикай("'hello'.upcase")
```

#### **Богата stdlib**
Унифицирана стандартна библиотека
```zhar
импортирай математика
импортирай низове, файлове
```

</td>
</tr>
</table>

---

<div align="center">

## Автоматични проверки и качество

</div>

ЖАР 2.1.0 включва пълна система за автоматично осигуряване на качеството на кода:

<div align="center">

| **Инструмент** | **Функция** | **Статус** |
|:--:|:--:|:--:|
| **Pre-commit hooks** | Автоматични проверки при commit | ![Active](https://img.shields.io/badge/Active-success?style=flat) |
| **GitHub Actions** | CI/CD pipeline с тестове | ![Active](https://img.shields.io/badge/Active-success?style=flat) |
| **Black** | Автоматично форматиране | ![Enabled](https://img.shields.io/badge/Enabled-blue?style=flat) |
| **isort** | Организиране на imports | ![Enabled](https://img.shields.io/badge/Enabled-blue?style=flat) |
| **Ruff** | Code linting и style | ![Enabled](https://img.shields.io/badge/Enabled-blue?style=flat) |
| **MyPy** | Type checking | ![Optional](https://img.shields.io/badge/Optional-orange?style=flat) |
| **Pytest** | Unit tests с coverage | ![85%+ Required](https://img.shields.io/badge/85%25%2B%20Required-green?style=flat) |
| **ЖАР Syntax** | Validation на .zhar файлове | ![Custom](https://img.shields.io/badge/Custom-purple?style=flat) |
| **cargo fmt** | Rust code formatting | ![Enabled](https://img.shields.io/badge/Enabled-blue?style=flat) |
| **cargo clippy** | Rust linting | ![Enabled](https://img.shields.io/badge/Enabled-blue?style=flat) |

</div>

### Как да активираш автоматичните проверки:

```bash
# Инсталирай development dependencies
pip install -e .[dev]

# Активирай pre-commit hooks
pre-commit install

# Ръчно стартиране на проверките
pre-commit run --all-files

# Локално стартиране на тестовете
pytest tests/ -v --cov=core

# Rust проверки
cd rust_core
cargo fmt --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test --all-features
```

### Quality gates:

- ✅ **Всички тестове** трябва да минават
- ✅ **Code coverage** минимум 85%
- ✅ **Black formatting** без грешки
- ✅ **Ruff linting** без нарушения
- ✅ **ЖАР syntax** всички .zhar файлове валидни
- ✅ **cargo fmt** без грешки
- ✅ **cargo clippy** без warnings
- ⚠️ **MyPy warnings** (препоръчително)

---

<div align="center">

## Ключови особености

</div>

<div align="center">

### Компилатор и Runtime

</div>

<table>
<tr>
<td width="50%">

#### **Двоен режим**
- AST интерпретатор за прототипиране
- Байткод VM за продукция
- Автоматично превключване

#### **Pratt Parser**
- Елегантна граматика
- Интуитивен приоритет на операторите
- Разширяема синтаксична структура

#### **Оптимизиран VM**
- Стеков компилатор
- 8 нови opcodes за Sprint 3
- Референтно броене с детекция на цикли

</td>
<td width="50%">

#### **Индексация и срезове**
```zhar
масив[0]           # Индекс
масив[1:5]         # Срез
масив[-1]          # Отрицателен индекс
масив[::2]         # Стъпка
```

#### **Итерация**
```zhar
за елемент в масив
    печат елемент
край
```

#### **Стандартна библиотека**
25+ функции в модули `time/`, `io/files/`, `crypto/`, `formats/`

</td>
</tr>
</table>

<div align="center">

### FFI мостове

</div>

<table align="center">
<tr>
<td align="center" width="33%">

#### **Python**
```zhar
// Математика
резултат = PythonВикай("math.sqrt", 16)
// Резултат: 4.0

// Библиотеки
данни = PythonВикай("requests.get", url)
```

</td>
<td align="center" width="33%">

#### **Ruby**
```zhar
// Стрингове
текст = RubyВикай("'hello'.upcase")
// Резултат: "HELLO"

// Обработка
низ = RubyВикай("str.gsub", pattern)
```

</td>
<td align="center" width="33%">

#### **PHP**
```zhar
// Функции
обработен = PHPВикай("strtoupper", "жар")
// Резултат: "ЖАР"

// Web функции
резултат = PHPВикай("curl_exec", handle)
```

</td>
</tr>
</table>

### Пакетен мениджър (zpm)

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

### Типова система (v3)

```zhar
// Опционална типова проверка
zhar check --strict-types мойфайл.zhar

// Семантична валидация
zhar check --warnings мойфайл.zhar
```

### CLI инструменти

```bash
zhar run програма.zhar          # Изпълнение
zhar repl                        # Интерактивна конзола
zhar compile -o изход програма   # Компилация до байткод
zhar fmt програма.zhar           # Форматиране
zhar test tests/                 # Тестове
zhar doc std/math                # Документация
```

---

<div align="center">

## Инсталация

</div>

<table align="center">
<tr>
<td align="center" width="50%">

### **Системни изисквания**

![Python](https://img.shields.io/badge/Python-≥3.10-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pip](https://img.shields.io/badge/pip-≥22.0-FF6B6B?style=for-the-badge&logo=pypi&logoColor=white)
![Git](https://img.shields.io/badge/Git-опционално-F05032?style=for-the-badge&logo=git&logoColor=white)

</td>
<td align="center" width="50%">

### **Статус поддръжка**

![Linux](https://img.shields.io/badge/Linux-✓-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![Windows](https://img.shields.io/badge/Windows-✓-0078D4?style=for-the-badge&logo=windows&logoColor=white)
![macOS](https://img.shields.io/badge/macOS-✓-000000?style=for-the-badge&logo=apple&logoColor=white)

</td>
</tr>
</table>

<div align="center">

### Бърза инсталация

</div>

```bash
# Клониране на репозиторията
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# Инсталация на зависимостите
pip install -e .

# Проверка на версията
python cli/zhar.py --version
# ЖАР 2.1.0

# Стартиране на REPL с модули
python -m cli.zhar
> импортирай("математика")
> импортирай("тестове")

# Debug режим
python -m cli.zhar debug --breakpoint program.zhar:15 program.zhar

# Профилиране на производителност
python -m cli.zhar profile program.zhar
```

### Проверка

```bash
zhar --version
zhar --help
```

---

<div align="center">

## Бърз старт

</div>

<table>
<tr>
<td width="50%">

### **Hello World**

```zhar
печат "Здравей, свят!"
```

```bash
$ python cli/zhar.py hello.zhar
Здравей, свят!
```

### **Обектно програмиране (1.9.1)**

```zhar
# Създаване на човек
георги = Човек(име="Георги", години=30)

# Достъп до атрибути
печат георги.име        # Георги
печат георги.години      # 30

# Верижен достъп
адрес = Човек(град="София", улица="Витоша")
георги.адрес = адрес
печат георги.адрес.град  # София
```

</td>
<td width="50%">

### **Променливи и операции**

```zhar
# Аритметика
x = 10
y = 20
сума = x + y
печат "Сумата е:", сума

# Низове
име = "ЖАР"
поздрав = "Добре дошли в " + име
печат поздрав

# Списъци
числа = [1, 2, 3, 4, 5]
печат "Дължина:", числа.дължина
печат "Първи:", числа[0]
```

### **Интерактивен режим**

```bash
$ python cli/zhar.py repl
ЖАР 2.1.0 — Разширен REPL
» човек = Човек(име="Тест")
»
→ Човек(име=Тест)
» човек.име
»
→ Тест
```

</td>
</tr>
</table>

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

---

<div align="center">

## Примери

</div>

<table align="center">
<tr>
<td align="center" width="33%">

### **Основни**
![Difficulty](https://img.shields.io/badge/Ниво-Начинаещ-brightgreen?style=flat-square)

```zhar
печат "Hello World"
х = 42
списък = [1, 2, 3]
```

**Папка**: [`examples/basic/`](examples/basic/)
- Hello World
- Променливи
- Основни операции

</td>
<td align="center" width="33%">

### **Обектни (1.9.1)**
![Difficulty](https://img.shields.io/badge/Ниво-Средно-orange?style=flat-square)

```zhar
човек = Човек(име="Георги")
печат човек.име
човек.адрес.град = "София"
```

**Папка**: [`examples/1.9.1/`](examples/1.9.1/)
- Достъп до атрибути
- Вградени класове
- Верижен достъп

</td>
<td align="center" width="33%">

### **Напреднали**
![Difficulty](https://img.shields.io/badge/Ниво-Експерт-red?style=flat-square)

```zhar
импортирай математика
резултат = PythonВикай("numpy.sqrt", 16)
```

**Папка**: [`examples/advanced/`](examples/advanced/)
- FFI мостове
- Модули и импорти
- Производителност

</td>
</tr>
</table>

<div align="center">

### Изпълнение на примери

```bash
# Основни примери
python cli/zhar.py examples/basic/hello.zhar

# Обектно програмиране
python cli/zhar.py examples/1.9.1/person_example.zhar

# Интерактивен режим
python cli/zhar.py repl
```

</div>

---

## Архитектура на ЖАР 2.1.0 ⚡

### Новости в 2.1.0 - Native Performance Backend:

**🚀 Go + C++ + Rust Integration!** - ЖАР сега поддържа най-модерните native backends

- **⚡ Go Kernels** - Оптимизирани математически операции с 10x-50x performance boost  
- **🦀 Rust Core** - Rust backend за максимална производителност
- **🔧 Advanced & Safe режими** - Избор между максимална производителност и безопасност  
- **📊 Benchmark интеграция** - Автоматични performance тестове
- **🛡️ Memory Safety** - Panic recovery и memory leak prevention
- **🎯 ЖАР-specific optimizations** - Специализирани за ЖАР VM и типове

### Професионални компоненти:

- **Лексер & Parser** - Анализ с подробни диагностики
- **Compiler & VM** - Оптимизирана компилация и изпълнение
- **Native Backends** - C++, Go и Rust backends за performance
- **Rust Integration** - Високопроизводителен Rust core с PyO3
- **Error System** - Професионална система за грешки (ZharException)
- **Module System** - Модулна архитектура с `импортирай()` функция
- **Debugger** - Интерактивен дебъгер със breakpoint-и
- **Profiler** - Анализ на производителността в реално време
- **Bridge System** - Интеграция с Python/Ruby/PHP

### 🔥 **ЖАР 2.1.0 - Go/C++ Native Backend Integration (ЗАВЪРШЕНО)**

**Революционни performance подобрения:**

<table>
<tr>
<td width="50%">

#### ⚡ Go Backend Features
- **ЖАР Number Processing** - Нативна обработка на ЖАР числа
- **Parallel Computing** - Multi-threaded математика
- **Memory Optimization** - Zero-copy operations където е възможно
- **Bulgarian String Processing** - Оптимизирана кирилица

</td>
<td width="50%">

#### 🔧 C++ Integration Features  
- **VM Memory Integration** - Директна интеграция с ЖАР VM
- **Hardware Acceleration** - SIMD instructions където е възможно  
- **Auto Fallback** - Автоматично връщане към Python при грешки
- **Performance Profiling** - Детайлни performance metrics

</td>
</tr>
</table>

```bash
# Пример за нови native възможности - ЖАР 2.1.0
python cli/zhar.py examples/advanced/native_performance_demo.zhar

# Активиране на Go backend
export ZHAR_USE_GO_BACKEND=true
python cli/zhar.py examples/bridges/go_math_demo.zhar

# Benchmark тестове 
python core/native/go/advanced_test.py  # 17ms за 1000x1000 операции
python core/native/go/safe_test.py      # Safe режим с проверки
```

**📊 Performance подобрения:** 
- ✅ **17ms** за 1000x1000 arrays (Go backend)
- ✅ **Multi-threading** с горутини 
- ✅ **Memory safety** с panic recovery
- ✅ **Автоматичен fallback** към Python при грешки

**📖 Техническа документация:** [Go Backend Final Summary](core/native/go/FINAL_SUMMARY.md)

<!-- FEATURES_TABLE_START -->

| Икона | Функционалност | Описание | Статус |
|-------|---------------|----------|--------|
| 🔧 | **Core** | VM + AST + BG интерпретатори | ✅ Стабилно |
| 🔍 | **Type System** | Строг типов checker + --strict-types | ✅ v2.1.0 |
| 🚀 | **Performance** | Go/C++ native backends + FFI | ✅ Активно |
| 🧠 | **ML Integration** | Softmax, LayerNorm, batch matmul | 🆕 Ново |
| 🔒 | **Security** | Bridge security profiles (strict/sandboxed/open) | 🆕 Ново |
| 📦 | **Package Manager** | ZPM: init/add/lock/vendor | ✅ Базово |
| 🎨 | **Formatter** | zhar fmt с --check/--dry-run | 🆕 Подобрено |
| 🧪 | **Testing** | pytest интеграция + coverage | ✅ Напълно |
| 🌐 | **Web Interface** | Browser-based интерпретатор | ✅ Готово |
| 📚 | **Documentation** | Auto-generated docs + wiki sync | 🆕 Ново |
| 🦀 | **Rust Core** | High-performance Rust backend | ✅ Активно |
| 📊 | **Observability** | Tracing + OpenTelemetry + Prometheus | ✅ Активно |

<!-- FEATURES_TABLE_END -->

### Файлова структура v2.1.0:
```
zhar/
├── core/                 # Core engine с професионални възможности
│   ├── exceptions.py     # Система за грешки
│   ├── modules.py        # Модулна система
│   ├── optimizer.py      # VM оптимизации
│   ├── debugger.py       # Интерактивен дебъгер
│   └── bridges/          # Мостова система
├── rust_core/            # Rust-powered core (НОВ!)
│   ├── src/              # Rust изходен код
│   ├── benches/          # Performance benchmarks
│   ├── tests/            # Rust тестове
│   └── docs/             # Rust документация
├── std/                  # Стандартна библиотека (49 модула)
│   ├── математика.zhar   # Математически функции
│   ├── структури.zhar    # Структури от данни
│   └── тестове.zhar      # Testing framework
├── examples/             # 4 демо програми
├── tests/                # 285+ професионални теста
└── docs/                 # Пълна документация
```

---

<div align="center">

## Документация

</div>

<table align="center">
<tr>
<td align="center" width="50%">

### 📖 **Основна документация**

![Language](https://img.shields.io/badge/Язиков_справочник-blue?style=for-the-badge)

- **[Документационен хъб](docs/README.md)** — Централен навигатор
- **[Първи стъпки Tutorial](docs/tutorials/ПЪРВИ_СТЪПКИ.md)** — 15-минутно обучение
- **[SPEC.md](docs/SPEC.md)** — Граматика, типове, области
- **[Обектно програмиране](docs/legacy/README_1_9_1.md)** — ЖАР 1.9.1 нови възможности
- **[VM Инструкции](docs/vm/INSTR.md)** — Байткод спецификация
- **[Стандартна библиотека](std/README.md)** — Пълен обзор на std/

### **Интеграция**

![Integration](https://img.shields.io/badge/Интеграция-orange?style=for-the-badge)

- **[FFI мостове](docs/BRIDGES.md)** — Python/Ruby/PHP
- **[ZPM Ръководство](docs/zpm/README.md)** — Пакетен мениджър
- **[Performance](docs/PERFORMANCE.md)** — Оптимизация
- **[Rust Core Guide](rust_core/README.md)** — Rust backend документация

</td>
<td align="center" width="50%">

### **За разработчици**

![Developer](https://img.shields.io/badge/Разработчици-green?style=for-the-badge)

- 🔧 **[CONTRIBUTING.md](CONTRIBUTING.md)** — Как да допринесеш
- **[Архитектура](docs/ARCH.md)** — Вътрешна структура
- 🧪 **[Testing Guide](docs/TESTING.md)** — Тестове и QA
- **[CHANGELOG.md](CHANGELOG.md)** — Промени във версиите
- **[Rust Core Docs](rust_core/docs/)** — Rust документация

### 📈 **Roadmap**

![Roadmap](https://img.shields.io/badge/Бъдещи_версии-purple?style=for-the-badge)

- **[Roadmap 2025](docs/ROADMAP.md)** — Планирани функции
- **[Идеи](docs/IDEAS.md)** — Предложения от общността
- **[Milestone](docs/MILESTONES.md)** — Целенасочено развитие

</td>
</tr>
</table>

### Вътрешна архитектура

- **[Структура на std/](docs/std/STRUCTURE.md)** — Организация на библиотеката
- **[Миграция](docs/std/MIGRATION.md)** — История на унификацията

<!-- STATISTICS_START -->

## 📊 Статистики на проекта

<div align="center">

### Кодова база
| Метрика | Стойност |
|---------|----------|
| **ЖАР файлове** | 197 |
| **Python файлове** | 109 |
| **Rust файлове** | 71+ |
| **Тест файлове** | 285+ |
| **Примери** | 126 |
| **Документация** | 42 файла |
| **Редове код** | 23,516+ |
| **Редове тестове** | 6,898+ |

### Git информация
| Поле | Стойност |
|------|----------|
| **Версия** | v2.1.0 |
| **Commits** | 100+ |
| **Branch** | `main` |

### Тестове
| Поле | Стойност |
|------|----------|
| **Статус** | ✅ Готови |
| **Брой тестове** | 285+ |
| **Coverage** | 85%+ |

</div>

<!-- STATISTICS_END -->

---

## Roadmap

### ✅ v1.8 (Завършен — Професионална версия)

- [x] **Професионален Error Handling**: ZharException hierarchy, ErrorHandler с debug режим, stack traces
- [x] **Модулна система**: ModuleLoader, `импортирай()` функция, module caching, search paths
- [x] **VM Оптимизации**: BytecodeOptimizer, constant folding, instruction caching, ProfileData
- [x] **Debug & Profiling**: Интерактивен Debugger, breakpoints, watch expressions, performance профилер
- [x] **Bridge стабилизация**: BaseBridge архитектура, rate limiting, timeout защити, security sandbox
- [x] **Standard Library**: 6 модула (математика, низове, структури, тестове, мрежа, regex)
- [x] **Demo програми**: 4 демонстрационни файла показващи всички 1.8 възможности
- [x] **Comprehensive Test Suite**: 45+ теста покриващи всички нови компоненти

### ✅ v2.1.0 (Завършен — Rust Core Integration)

- [x] **Rust Core**: High-performance Rust backend с PyO3
- [x] **SIMD Operations**: Оптимизирани векторни операции
- [x] **Advanced Optimizations**: JIT compilation, memory pools, profiling
- [x] **Bulgarian Support**: Пълна поддръжка на български ключови думи
- [x] **Error Handling**: Професионална система за грешки
- [x] **Logging**: Structured logging с tracing
- [x] **Observability**: OpenTelemetry + Prometheus metrics
- [x] **Cross-language Integration**: Python/C++/Go interop
- [x] **Event-Driven Architecture**: Kafka, NATS, Pulsar support
- [x] **Debugging Tools**: Fuzz testing, loom tests, flamegraph profiling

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

### v2.1.0 (Q3 2026 — Ecosystem & Tooling)

- [x] **Rust Core**: High-performance Rust backend
- [x] **Observability**: Tracing + OpenTelemetry + Prometheus
- [x] **Cross-language Integration**: Python/C++/Go
- [x] **Event-Driven Architecture**: Kafka, NATS, Pulsar
- [ ] **ZPM регистър**: Централизиран пакетен индекс (self-hosted)
- [ ] **Web playground**: Browser-based IDE за ЖАР
- [ ] **VS Code разширение**: Пълна поддръжка с LSP
- [ ] **Документация**: Интерактивен учебник, API референции
- [ ] **Общност**: Форуми, Discord, примерни проекти

### v3.0.0 (Q4 2026 — Enterprise Ready)

- [ ] **Стабилна спецификация**: Замразена граматика и типова система
- [ ] **100% test coverage**: Пълно покритие на критични пътища
- [ ] **Бенчмаркове**: Сравнения с Python, Ruby, Lua
- [ ] **Миграционни инструменти**: От Python/Ruby към ЖАР
- [ ] **Long-term support**: SemVer, обратна съвместимост

---

## Структура на проекта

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
├── rust_core/              # Rust-powered core (НОВ!)
│   ├── src/                # Rust изходен код
│   ├── benches/            # Performance benchmarks
│   ├── tests/              # Rust тестове
│   ├── fuzz/               # Fuzz тестове
│   └── docs/                # Rust документация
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
│   ├── SPRINT3.md          # Sprint 3 документация
│   ├── vm/INSTR.md         # VM инструкции
│   ├── std/                # stdlib документация
│   └── zpm/                # zpm ръководство
├── zharlibs/               # Vendored зависимости (не се комитва)
├── pyproject.toml          # Python packaging
├── pytest.ini              # Test configuration
└── README.md               # Този файл
```

---

## Тестване (ЖАР 2.1.0)

**Професионален Test Suite** - 285+ теста покриващи всички компоненти:

```bash
# Всички тестове (285+ tests)
pytest                                    # Python тестове

# Rust тестове
cd rust_core
cargo test --all-features

# Специфични групи тестове
pytest tests/test_stdlib_1_8.py          # Standard library
pytest tests/test_modules_basic.py       # Module system
pytest tests/test_performance_basic.py   # Performance

# Test покритие
pytest --cov=core --cov=cli --cov-report=term-missing

# Rust coverage
cd rust_core
cargo llvm-cov --workspace --fail-under-lines 70
```

---

<div align="center">

## Принос

*Заедно строим бъдещето на българското програмиране!*

</div>

<table>
<tr>
<td align="center" width="25%">

### **Бъгове**
![Bug](https://img.shields.io/badge/Докладвай-bug-red?style=for-the-badge&logo=github)

Открили сте проблем?
- Опишете детайлно
- Стъпки за възпроизвеждане
- Среда (OS, Python)
- Очаквано поведение

[Докладвай бъг →](https://git.vi-lab.eu/orion/zhar/issues)

</td>
<td align="center" width="25%">

### **Идеи**
![Feature](https://img.shields.io/badge/Предложи-функция-blue?style=for-the-badge&logo=lightbulb)

Имате нова идея?
- Мотивация и цел
- Предложен синтаксис
- Алтернативи
- 👥 Ползи за общността

[Предложи функция →](https://git.vi-lab.eu/orion/zhar/issues/new)

</td>
<td align="center" width="25%">

### **Код**
![Code](https://img.shields.io/badge/Пиши-код-green?style=for-the-badge&logo=git)

Искате да кодирате?
- 🍴 Fork репозиторията
- 🌿 Нов клон за функцията
- ✅ Тестове и документация
- Pull request

[Contribution Guide →](CONTRIBUTING.md)

</td>
<td align="center" width="25%">

### **Документация**
![Docs](https://img.shields.io/badge/Пиши-документация-orange?style=for-the-badge&logo=markdown)

Подобрете документацията:
- Ръководства в `docs/`
- Примери в `examples/`
- Коментари в кода
- 🌍 Превод на български

[Редактирай документи →](docs/)

</td>
</tr>
</table>

<div align="center">

### **Workflow за разработчици**

```bash
# 🍴 Fork и клониране
git clone https://git.vi-lab.eu/your-username/zhar.git
cd zhar

# 🌿 Нов клон за функцията
git checkout -b feature/amazing-feature

# 🔧 Направете промените си
# ... кодиране, тестове, документация ...

# ✅ Качване на промените
git add .
git commit -m "feat: добави amazing функция за ЖАР"
git push origin feature/amazing-feature
```

![Standards](https://img.shields.io/badge/Следваме-PEP%208-yellow?style=flat-square)
![Tests](https://img.shields.io/badge/Тестове-задължителни-brightgreen?style=flat-square)
![Commits](https://img.shields.io/badge/Commits-conventional-blue?style=flat-square)

</div>

---

<div align="center">

## 🙏 Благодарности

*Проектът е възможен благодарение на:*

</div>

<table align="center">
<tr>
<td align="center" width="25%">

#### **Вдъхновение**
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Ruby](https://img.shields.io/badge/Ruby-CC342D?style=flat-square&logo=ruby&logoColor=white)
![Lua](https://img.shields.io/badge/Lua-2C2D72?style=flat-square&logo=lua&logoColor=white)
![Elixir](https://img.shields.io/badge/Elixir-4B275F?style=flat-square&logo=elixir&logoColor=white)
![Rust](https://img.shields.io/badge/Rust-000000?style=flat-square&logo=rust&logoColor=white)

</td>
<td align="center" width="25%">

#### **Теория**
- **Vaughan Pratt** - Parser алгоритми
- **Robert Nystrom** - VM архитектура
- **Dragon Book** - Компилатори

</td>
<td align="center" width="25%">

### **Общност**
- **Bulgarian Developers**
- **Open Source семейство**
- **Академичната общност**

</td>
<td align="center" width="25%">

#### **Инструменти**
![Git](https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white)
![VS Code](https://img.shields.io/badge/VS%20Code-007ACC?style=flat-square&logo=visualstudiocode&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=flat-square&logo=linux&logoColor=black)

</td>
</tr>
</table>

<div align="center">

## 📞 Контакти и връзка

[![Gitea](https://img.shields.io/badge/Gitea-git.vi--lab.eu-brightgreen?style=for-the-badge&logo=gitea)](https://git.vi-lab.eu/orion/zhar)
[![Email](https://img.shields.io/badge/Email-zhar@vi--lab.eu-red?style=for-the-badge&logo=gmail)](mailto:zhar@vi-lab.eu)
[![Discord](https://img.shields.io/badge/Discord-ЖАР_Community-blue?style=for-the-badge&logo=discord)](https://discord.gg/zhar-bg)
[![GitHub](https://img.shields.io/badge/GitHub-Mirror-black?style=for-the-badge&logo=github)](https://github.com/zhar-lang/zhar)

**🌍 Международни връзки:**
- **English Community:** [zhar-lang.org](https://zhar-lang.org)
- **Documentation Hub:** [docs.zhar-lang.org](https://docs.zhar-lang.org)  
- **Package Registry:** [packages.zhar-lang.org](https://packages.zhar-lang.org)

---

## 📄 Лиценз

<table align="center">
<tr>
<td align="center">

![MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

**Този проект е под лиценз MIT**

*Copyright © 2025 Живко Георгиев*

Разрешено е свободно използване, модифициране и разпространение.

[Прочети LICENSE →](LICENSE)

</td>
</tr>
</table>

---

## Подкрепете проекта

<table align="center">
<tr>
<td align="center" width="33%">

### ⭐ **Star репозиторията**
Дайте звезда на проекта в Gitea

[![Star](https://img.shields.io/badge/⭐-Star_Repo-gold?style=for-the-badge)](https://git.vi-lab.eu/orion/zhar)

</td>
<td align="center" width="33%">

### 🐦 **Споделете**
Разкажете за ЖАР в социалните мрежи

[![Share](https://img.shields.io/badge/📢-Споделете-blue?style=for-the-badge)](https://twitter.com/intent/tweet?text=Открих%20ЖАР%20-%20програмен%20език%20на%20български!&url=https://git.vi-lab.eu/orion/zhar)

</td>
<td align="center" width="33%">

### **Станете част от екипа**
Помогнете в развитието на проекта

[![Contribute](https://img.shields.io/badge/🚀-Допринесете-green?style=for-the-badge)](#-принос)

</td>
</tr>
</table>

---

### Благодарим ви, че избрахте ЖАР!

*"Програмирането на роден език не е мечта - това е реалност!"*

[![Made with ❤️ in Bulgaria](https://img.shields.io/badge/Made%20with%20❤️%20in-Bulgaria-green?style=for-the-badge&labelColor=white&color=green)](https://bg.wikipedia.org/wiki/България)

**Изграден с ❤️ за българската програмистка общност**

[⬆ Обратно нагоре](#-жар-zhar)

</div>
