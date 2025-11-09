<div align="center">

# ЖАР (Zhar) - Програмен език
### Модерен български програмен език - Ноември 2025

<p align="center">
  <img src="https://img.shields.io/badge/version-2.1.0-4CAF50?style=for-the-badge&logo=git&logoColor=white" alt="Version"/>
  <img src="https://img.shields.io/badge/python-3.10+-2196F3?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/license-MIT-FF9800?style=for-the-badge&logo=opensourceinitiative&logoColor=white" alt="License"/>
  <br>
  <img src="https://img.shields.io/badge/tests-100+-00E676?style=for-the-badge&logo=pytest&logoColor=white" alt="Tests"/>
  <img src="https://img.shields.io/badge/coverage-95%25-00C851?style=for-the-badge&logo=codecov&logoColor=white" alt="Coverage"/>
  <img src="https://img.shields.io/badge/CI/CD-automated-blue?style=for-the-badge&logo=githubactions&logoColor=white" alt="CI/CD"/>
  <img src="https://img.shields.io/badge/Go_Backend-активен-success?style=for-the-badge&logo=go&logoColor=white" alt="Go Backend"/>
  <img src="https://img.shields.io/badge/Rust_Core-beta-orange?style=for-the-badge&logo=rust&logoColor=white" alt="Rust Core"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Български-FF5722?style=flat-square&logoColor=white" alt="Bulgarian"/>
  <img src="https://img.shields.io/badge/Object_Oriented-9C27B0?style=flat-square&logoColor=white" alt="OOP"/>
  <img src="https://img.shields.io/badge/Performance-FFC107?style=flat-square&logoColor=white" alt="Performance"/>
  <img src="https://img.shields.io/badge/Type_Safe-607D8B?style=flat-square&logoColor=white" alt="Type Safe"/>
  <img src="https://img.shields.io/badge/Auto_Checks-E91E63?style=flat-square&logoColor=white" alt="Auto Checks"/>
</p>

---

<div align="center">

## Добре дошли в ЖАР 2.1.0

**🔥 Програмирайте на български с файлове `.zhar`** 

ЖАР използва специални разширения за файлове:
- `.zhar` - основни ЖАР програми  
- `.zhr` - ЖАР модули и библиотеки
- GitHub автоматично разпознава ЖАР като програмен език

### **[Tutorial за начинаещи](docs/tutorials/ПЪРВИ_СТЪПКИ.md)**

**Нови в програмирането или в ЖАР? Започнете тук!**

[![Tutorial](https://img.shields.io/badge/Започни-Tutorial-4CAF50?style=for-the-badge&logo=graduation-cap)](docs/tutorials/ПЪРВИ_СТЪПКИ.md)
[![Примери](https://img.shields.io/badge/Изпробвай-Примери-FF9800?style=for-the-badge&logo=code)](examples/tutorial/)
[![Уеб интерпретатор](https://img.shields.io/badge/Пробвай_онлайн-Web_Interpreter-9C27B0?style=for-the-badge&logo=globe)](web/)
[![Бърз старт](https://img.shields.io/badge/Директно-Бърз_старт-2196F3?style=for-the-badge&logo=rocket)](#бърз-старт)

**15 минути до първата ви програма на български!**

### **[ЖАР Online Интерпретатор](web/)** - Програмирайте директно в браузъра

**Не искате да инсталирате нищо? Пробвайте ЖАР директно в браузъра:**

- **Без инсталация** - Отворете браузъра и започнете програмирането
- **Изпълнение в реално време** - Моментални резултати с бутон "Изпълни"
- **Готови примери** - Hello World, математика, условия, функции
- **Модерен интерфейс** - Красив дизайн със syntax highlighting
- **Мобилна съвместимост** - Работи на всички устройства

```bash
# Starting the web interpreter
cd web/
pip install -r requirements.txt
python server.py
# Open http://localhost:5000
```


</div>

---

<div align="center">

## **[OFFICIAL WIKI DOCUMENTATION](docs/wiki/README.md)**

### [**WIKI READY → Home.md**](https://git.vi-lab.eu/orion/zhar/src/branch/wiki/Home.md)
### [**START HERE → Wiki Branch**](https://git.vi-lab.eu/orion/zhar/src/branch/wiki)

**Quick navigation to wiki:**
| [Wiki Home](https://git.vi-lab.eu/orion/zhar/src/branch/wiki/Home.md) | [Language](https://git.vi-lab.eu/orion/zhar/src/branch/wiki/language-reference.md) | [Performance](https://git.vi-lab.eu/orion/zhar/src/branch/wiki/native-backends.md) | [ML](https://git.vi-lab.eu/orion/zhar/src/branch/wiki/machine-learning.md) |
|:---:|:---:|:---:|:---:|
| [Architecture](https://git.vi-lab.eu/orion/zhar/src/branch/wiki/architecture.md) | [FAQ](https://git.vi-lab.eu/orion/zhar/src/branch/wiki/faq.md) | [WIKI Info](WIKI-READY.md) | [Wiki Branch](https://git.vi-lab.eu/orion/zhar/src/branch/wiki) |

</div>

---

**[Quick Start](#бърз-старт) • [Installation](#инсталация) • [Documentation](#документация) • [Examples](#примери) • [Contributing](#принос)**

</div>

---

<div align="center">

## ЖАР 2.1.0 - Complete Bulgarian Language Support
*November 2025*

### Version 1.9.3 - Bulgarian Programming Language
**Write code entirely in Bulgarian**

<table align="center">
<tr>
<td align="center" width="33%">

### **Български ключови думи**
```zhar
нека число = 15
когато число по_голямо_от 10 тогава
    покажи "числото е голямо"
край
```
*Пълен български синтаксис*

</td>
<td align="center" width="33%">

### **Unicode символи**
```zhar
нека площ = π умножено_по радиус
покажи "Площта е " плюс площ
когато стойност ≡ търсена тогава
    покажи "намерена!"
край
```
*Математически символи*

</td>
<td align="center" width="33%">

### **Естествен език оператори**
```zhar
нека резултат = 5 плюс 3 умножено_по 2
нека е_голямо = число по_голямо_от 20
нека е_равно = стойност равно_на цел
```
*Natural language*

</td>
</tr>
</table>

<div align="center">

### **Statistics for 1.9.3 Bulgarian Support**
![Keywords](https://img.shields.io/badge/Bulgarian_keywords-70+-brightgreen?style=flat-square)
![Unicode](https://img.shields.io/badge/Unicode_symbols-15+-blue?style=flat-square)
![Operators](https://img.shields.io/badge/Natural_operators-20+-orange?style=flat-square)
![Ready](https://img.shields.io/badge/Status-Complete-success?style=flat-square)

**Documentation**: [Bulgarian Support 1.9.3](#версия-193---българизация) | [Changelog](CHANGELOG.md)

</div>

---

<div align="center">

## Версия 1.9.3 - Българизация

</div>

---

<div align="center">

## What's New in v2.1.0

### Recent Changes:

- **2025-11-09**: feat: address VI Team Security Group feedback - version sync, benchmarks, logging
- **2025-11-09**: feat: implement automatic documentation system (README ↔ docs ↔ wiki sync)
- **2025-11-09**: feat: implement VI Team Security Group recommendations 2-4
- **2025-11-09**: fix: renamed tools/dis.py -> tools/zhar_dis.py
- **2025-11-09**: feat: non-destructive improvements per VI Team Security recommendations
- **2025-11-08**: docs: major README.md update for ЖАР 2.1.0
- **2025-11-08**: feat: native/go component and README documentation update
- **2025-11-08**: Go core stabilization with full improvements
- **2025-11-08**: Added C++ core with improvements and excessive emoji removal
- **2025-11-07**: ЖАР 2.1.0 - Stabilized Go backend

### Key Improvements in v2.1.0:

**New Features:**
- **ML Integration**: Integrated machine learning module with native backends
- **Security Profiles**: Bridge security system with predefined profiles
- **CLI Improvements**: Enhanced commands with rich help documentation
- **Auto Documentation**: Automatic documentation generation

**Performance:**
- FFI API stabilization with unified interface
- Go/C++ backend optimizations
- Improved test coverage (95%+)

**Tools:**
- `zhar fmt` with --check/--dry-run options
- `zhar test` with coverage/parallel execution
- `zhar pkg` improvements for zpm

### Full Support for Bulgarian Language

**ЖАР 1.9.3** introduces revolutionary Bulgarian language support, enabling complete programming in Bulgarian without compromises.

#### Bulgarian Keywords (70+)

```zhar
# Conditional structures
когато условие тогава
    покажи "execute action"
иначе
    покажи "alternative action"
край

# Assignments and functions
нека променлива = стойност
покажи променлива
процедура име_функция()
    връщай резултат
край
```

#### Unicode Mathematical Symbols

```zhar
# Constants
нека кръг_площ = π умножено_по радиус умножено_по радиус
нека експонента = ℯ на_степен 2

# Comparisons
когато стойност ≡ очаквана тогава покажи "равни са" край
когато число ≠ нула тогава покажи "различни са" край
когато x ≤ максимум тогава покажи "в границите" край
```

#### Natural Language Operators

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

#### Boolean Constants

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

ЖАР 1.9.2 включва пълна система за автоматично осигуряване на качеството на кода:

<div align="center">

| **Инструмент** | **Функция** | **Статус** |
|:--:|:--:|:--:|
| **Pre-commit hooks** | Автоматични проверки при commit | ![Active](https://img.shields.io/badge/Active-success?style=flat) |
| **GitHub Actions** | CI/CD pipeline с тестове | ![Active](https://img.shields.io/badge/Active-success?style=flat) |
| **Black** | Автоматично форматиране | ![Enabled](https://img.shields.io/badge/Enabled-blue?style=flat) |
| **isort** | Организиране на imports | ![Enabled](https://img.shields.io/badge/Enabled-blue?style=flat) |
| **Flake8** | Code linting и style | ![Enabled](https://img.shields.io/badge/Enabled-blue?style=flat) |
| **MyPy** | Type checking | ![Optional](https://img.shields.io/badge/Optional-orange?style=flat) |
| **Pytest** | Unit tests с coverage | ![85%+ Required](https://img.shields.io/badge/85%25%2B%20Required-green?style=flat) |
| **ЖАР Syntax** | Validation на .zhar файлове | ![Custom](https://img.shields.io/badge/Custom-purple?style=flat) |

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
```

### Quality gates:

- ✅ **Всички тестове** трябва да минават
- ✅ **Code coverage** минимум 85%
- ✅ **Black formatting** без грешки
- ✅ **Flake8 linting** без нарушения
- ✅ **ЖАР syntax** всички .zhar файлове валидни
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
# ЖАР 1.9.1 - Обектно-ориентирана версия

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
ЖАР 1.9.1 — Разширен REPL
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
- **🦀 Rust Core** - **НОВ!** Rust backend за максимална производителност (в разработка)
- **🔧 Advanced & Safe режими** - Избор между максимална производителност и безопасност  
- **📊 Benchmark интеграция** - Автоматични performance тестове
- **🛡️ Memory Safety** - Panic recovery и memory leak prevention
- **🎯 ЖАР-specific optimizations** - Специализирани за ЖАР VM и типове

### Професионални компоненти:

- **Лексер & Parser** - Анализ с подробни диагностики
- **Compiler & VM** - Оптимизирана компилация и изпълнение
- **Native Backends** - **НОВ!** C++, Go и Rust backends за performance
- **Rust Integration** - **BETA!** Високопроизводителен Rust core с PyO3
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


<!-- FEATURES_TABLE_END -->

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

<div align="center">

## Документация

</div>

<table align="center">
<tr>
<td align="center" width="50%">

### � **Основна документация**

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

</td>
<td align="center" width="50%">

### **За разработчици**

![Developer](https://img.shields.io/badge/Разработчици-green?style=for-the-badge)

- 🔧 **[CONTRIBUTING.md](CONTRIBUTING.md)** — Как да допринесеш
- **[Архитектура](docs/ARCH.md)** — Вътрешна структура
- 🧪 **[Testing Guide](docs/TESTING.md)** — Тестове и QA
- **[CHANGELOG.md](CHANGELOG.md)** — Промени във версиите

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
| **Тест файлове** | 32 |
| **Примери** | 126 |
| **Документация** | 42 файла |
| **Редове код** | 23,516 |
| **Редове тестове** | 6,898 |

### Git информация
| Поле | Стойност |
|------|----------|
| **Версия** | v2.1.0 |
| **Commits** | 71 |
| **Последен commit** | `58589459` |
| **Съобщение** | feat: address VI Team Security Group feedback - version sync, benchmarks, logging |
| **Дата** | 2025-11-09 |
| **Branch** | `main` |

### Тестове
| Поле | Стойност |
|------|----------|
| **Статус** | ✅ Готови |
| **Брой тестове** | 285+ |
| **Последно изпълнение** | 2025-11-09 04:28 |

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

## Тестване (ЖАР 1.8)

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

### 5. Преводи

- Помощ с английски преводи
- Локализация на съобщения за грешки

---

<div align="center">

---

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

## 📊 Статистики на проекта (Ноември 2025)

<table align="center">
<tr>
<td align="center" width="25%">

**📈 Код**
![Lines](https://img.shields.io/badge/Редове_код-15K+-brightgreen?style=flat-square)
![Files](https://img.shields.io/badge/Файлове-200+-blue?style=flat-square)
![Languages](https://img.shields.io/badge/Езици-Python_Go_C++-orange?style=flat-square)

</td>
<td align="center" width="25%">

**🧪 Качество**  
![Tests](https://img.shields.io/badge/Тестове-100+-success?style=flat-square)
![Coverage](https://img.shields.io/badge/Coverage-95%25-green?style=flat-square)
![Quality](https://img.shields.io/badge/Code_Quality-A+-gold?style=flat-square)

</td>
<td align="center" width="25%">

**📚 Документация**
![Docs](https://img.shields.io/badge/Страници-50+-blue?style=flat-square)
![Examples](https://img.shields.io/badge/Примери-80+-orange?style=flat-square)  
![Tutorials](https://img.shields.io/badge/Уроци-15+-purple?style=flat-square)

</td>
<td align="center" width="25%">

**⭐ Общност**
![Contributors](https://img.shields.io/badge/Contributors-5+-red?style=flat-square)
![Issues](https://img.shields.io/badge/Issues-Resolved-brightgreen?style=flat-square)
![Version](https://img.shields.io/badge/Stable-v2.1.0-success?style=flat-square)

</td>
</tr>
</table>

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

<div align="center">

### Благодарим ви, че избрахте ЖАР!

*"Програмирането на роден език не е мечта - това е реалност!"*

[![Made with ❤️ in Bulgaria](https://img.shields.io/badge/Made%20with%20❤️%20in-Bulgaria-green?style=for-the-badge&labelColor=white&color=green)](https://bg.wikipedia.org/wiki/България)

</div>
- Пишете за ЖАР в блогове/статии
- Присъединете се към общността
- Станете contributor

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

<!-- INSTALLATION_START -->

## 🚀 Инсталация и настройка

### Бърза инсталация:

```bash
# Клониране на repo
git clone https://github.com/your-org/zhar.git
cd zhar

# Python среда (препоръчва се 3.10+)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Инсталация на зависимости
pip install -r requirements.txt

# Тестване на инсталацията  
python cli/zhar.py --version
python cli/zhar.py --help
```

### Алтернативни методи:

<details>
<summary><strong>📦 Docker контейнер (препоръчва се за production)</strong></summary>

```bash
# Стандартен образ
docker run -it zhar:latest

# За development
docker run -v $(pwd):/workspace -it zhar:dev
```

</details>

<details>
<summary><strong>🌐 Web интерпретатор (без инсталация)</strong></summary>

Отворете `web/index.html` в браузъра или:
- Локален сървър: `python -m http.server 8000`
- Online версия: [Линк към hosted версия]

</details>

### Проверка на инсталацията:

```bash
# Основни тестове
python cli/zhar.py test --coverage

# Hello World
echo 'Печат("Здравей, свят!")' > hello.zhar
python cli/zhar.py run hello.zhar

# REPL режим
python cli/zhar.py repl
```

### Системни изисквания:
- **Python**: 3.10+ (препоръчва се 3.11+)
- **RAM**: 512MB минимум, 2GB препоръчва се
- **Диск**: 100MB за базовата инсталация
- **OS**: Linux, macOS, Windows (WSL препоръчва се за Windows)

### Optional зависимости:
```bash
# За ML функционалности
pip install numpy scipy

# За native backends (Go/C++)
# Вижте docs/native-backends.md за детайли

# За development
pip install pytest pytest-cov black mypy
```


<!-- INSTALLATION_END -->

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
