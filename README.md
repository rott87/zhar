# 🇧🇬 ЖАР (Zhar)

![MIT](https://img.shields.io/badge/license-MIT-brightgreen)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Version](https://img.shields.io/static/v1?label=version&message=3.0.0-beta.2&color=blue)
![Status](https://img.shields.io/badge/status-active%20development-green)
![Tests](https://img.shields.io/badge/tests-92%20passing-brightgreen)

**ЖАР** е модерен програмен език с български синтаксис. Подходящ за обучение, прототипиране и интеграция с native backends.

---

## 🚀 Бърз старт

### Инсталация

```bash
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
zhar --version
```

### Hello World

```zhar
печат("Здравей, свят!")
```

```bash
zhar run hello.zhar
```

### Playground (Web IDE)

```bash
cd playground_v3 && python server.py
# → http://localhost:8080
```

---

## 💡 Примери

### Променливи и операции
```zhar
нека x = 10
нека y = 20
нека сума = x + y
печат("Сумата е:", сума)
```

### Условия
```zhar
нека възраст = 18
ако възраст >= 18 тогава
    печат("Пълнолетен")
иначе
    печат("Непълнолетен")
край
```

### Функции
```zhar
функция удвои(х: число) -> число
    връщай х * 2
край

печат(удвои(21))  # 42
```

### Цикли
```zhar
за i в диапазон(1, 5)
    печат(i)
край

нека брояч = 0
докато брояч < 3
    печат(брояч)
    нека брояч = брояч + 1
край
```

**Повече примери:** [`examples/`](examples/) | [`docs/EXAMPLES.md`](docs/EXAMPLES.md)

---

## 📊 Текущо състояние (v3.0.0-beta.2)

### ✅ Завършени компоненти

| Компонент | Статус | Описание |
|-----------|--------|----------|
| **VM Безопасност** | ✅ | Инварианти, лимити, sandbox, детерминизъм |
| **Компилатор (C++ Core v3)** | ✅ | Unicode lexer, parser, ZIR, VM |
| **Rust Core** | ✅ | High-performance backend, PyO3 |
| **ZPM v2.1** | ✅ | Package manager с registry, security, semver |
| **LSP Server** | ✅ | Autocomplete, hover, diagnostics |
| **Типова система** | ✅ | 16 типа, generics, type inference |
| **Unicode/i18n** | ✅ | UTF-8, NFC, български ключови думи |
| **Оптимизации** | ✅ | JIT, кеширане, 50-70% по-бързо |

### 🔧 В процес

| Компонент | Статус | Описание |
|-----------|--------|----------|
| **Playground v3** | 🟡 | Web IDE с run/fmt/doc API |
| **Публична документация** | 🟡 | docs.zhar.bg (MkDocs готов) |
| **10+ официални пакета** | 🟡 | ZPM registry |

---

## 🏗️ Архитектура

```
Изходен код (.zhar)
        ↓
    Лексер (Unicode-first)
        ↓
    Парсер (Recursive descent)
        ↓
       AST (с Span tracking)
        ↓
  Семантика / Типова проверка
        ↓
   ZIR (Intermediate Representation)
        ↓
   VM / Native код (Rust/C++)
```

**Производителност:**
- **5–50x по-бърз от CPython** при числени изчисления
- **≥3-10× ускорение** с Rust backend
- **~50-70% по-бързо** с всички оптимизации

---

## 📁 Структура на проекта

```
zhar/
├── cli/                    # CLI интерфейс
├── core/                   # Python ядро
│   ├── syntax/             # Lexer, Parser, AST
│   ├── vm/                 # VM подсистеми
│   ├── bridges/            # FFI мостове (Python, Ruby, PHP)
│   └── native/cpp/         # C++ Core v3
├── rust_core/              # Rust backend (high-performance)
├── lsp/                    # LSP Server (Rust)
├── std/                    # Стандартна библиотека (59 модула)
├── zpm/                    # Package Manager v2.1
├── examples/               # Примери (204+ файла)
├── tests/                  # Тестове (242 файла)
└── docs/                   # Документация
```

---

## 📚 Документация

### Основни
- **[Quick Start](docs/QUICK_START.md)** - Бърз старт
- **[Примери](docs/EXAMPLES.md)** - Езикови примери
- **[Roadmap](docs/ROADMAP.md)** - План за развитие

### Технически
- **[Граматика (EBNF)](docs/grammar/grammar.ebnf)** - Формална граматика
- **[VM инструкции](docs/vm/INSTR.md)** - Bytecode спецификация
- **[Rust Core](rust_core/README.md)** - Rust backend документация
- **[C++ Core](core/native/cpp/ARCHITECTURE.md)** - C++ архитектура

### Инструменти
- **[VS Code / LSP](docs/VSCODE_LSP_INSTALL.md)** - IDE интеграция
- **[ZPM Spec](docs/ZPM_SPEC.md)** - Package Manager
- **[Docker Guide](docs/DOCKER_GUIDE.md)** - Контейнери

---

## 🛠️ CLI команди

```bash
# Изпълнение
zhar run program.zhar

# REPL
zhar repl

# Компилация
zhar compile program.zhar -o output

# Проверка на типове
zhar check program.zhar

# Форматиране
zhar fmt program.zhar

# Safe VM режим (всички проверки)
zhar run --safe-vm program.zhar

# Sandbox режим
zhar run --sandbox program.zhar
```

---

## 📦 ZPM (Package Manager)

```bash
# Инициализация
zpm init my_project

# Добавяне на зависимост
zpm add json_utils

# Инсталиране
zpm install

# Публикуване
zpm publish
```

**Функции:**
- ✅ Semver 2.0.0 валидация
- ✅ ed25519 сигнатури
- ✅ Mirror/fallback механизъм
- ✅ Security политики (ENFORCE/WARN/NONE)

---

## 🧪 Тестване

```bash
# Всички тестове
pytest tests/

# Само ZPM тестове
pytest tests/zpm/

# Golden тестове
pytest tests/golden/

# С coverage
pytest --cov=core tests/
```

---

## 🤝 Как да допринесеш

1. Форкни и създай клон
2. Добави тестове
3. Следвай стила (`ruff check .`, `black .`)
4. Изпрати Merge Request

**[CONTRIBUTING.md](CONTRIBUTING.md)** - Пълно ръководство

---

## 📄 Лиценз

**MIT License** - [LICENSE](LICENSE)

---

## 📞 Контакти

- **Gitea:** https://git.vi-lab.eu/orion/zhar
- **Email:** rott@mail.bg
- **Discord:** ЖАР Community

---

## 📜 Детайлна история

<details>
<summary>🔍 Кликни за пълна история на версиите</summary>

### v3.0.0-beta.2 (ноември 2025) - Текуща версия

**VM Безопасност (Приоритет 0):**
- ✅ VM инварианти (stack, call stack, types, IP)
- ✅ Step limit ("Fuel") защита от безкрайни цикли
- ✅ Memory limit и tracking
- ✅ FFI слой с бял/черен списък
- ✅ Sandbox режими (--no-fs, --no-net, --sandbox)
- ✅ Детерминистичен random и време
- ✅ VM trace и debug режими

**ZPM v2.1 (Приоритет 6):**
- ✅ Централен registry клиент (`registry_client.py`)
- ✅ Security политики (`security_policies.py`)
- ✅ Пълна Semver валидация (`semver_validation.py`)
- ✅ CLI v3 с 12 команди
- ✅ Mirror/fallback, кеширане, tarball

**LSP Server (Приоритет 7):**
- ✅ Контекстно-осъзнат autocomplete
- ✅ Hover с документация
- ✅ Real-time error checking с debouncing
- ✅ Code analysis и suggestions
- ✅ Find references

### v2.2.x (ноември 2025)

- **v2.2.27** - Rust Analyzer поправки, LSP Python парсер
- **v2.2.26** - C++ Core v2 паралелизъм, CLI updates
- **v2.2.25** - Python Core memory оптимизации
- **v2.2.24** - C++ Core стабилизация
- **v2.2.23** - Rust Core стабилизация
- **v2.2.22** - Performance оптимизации, MVP 0.1
- **v2.2.21** - Core Syntax, Semantic Analyzer
- **v2.2.20** - Frontend/Backend разделяне, FFI/Bridges
- **v2.2.19** - Frontend/Backend архитектура
- **v2.2.18** - VM рефакторинг, Sandbox, Static typing
- **v2.2.17** - Parser подобрения (иначе ако, импортирай)
- **v2.2.16** - Поправка на български код (връщай)
- **v2.2.2** - Type annotations подобрения
- **v2.2.0** - Unicode и локализация

### v2.1.x (ноември 2025)

- **v2.1.1** - Comprehensive Testing, EBNF Coverage
- **v2.1.0** - C++ Core v3 архитектура

### v2.0.0 (ноември 2025)

- RAII C++ Backend
- 15-минутен tutorial
- Web интерпретатор
- Организирана документация

### v1.x (май-октомври 2025)

- **v1.8+** - ModuleLoader, VM оптимизации, Debug, Standard Library, Bridges
- **v1.0.3** - CLI подобрения
- **v1.0.0a1** - Първа алфа версия

</details>

---

<details>
<summary>📊 Кликни за подробни метрики</summary>

### Кодова база
- **204+ .zhar файла** - реален код и примери
- **121 примера** в `examples/`
- **10,536+ реда** ЖАР код
- **242 тест файла**
- **59 std модула**

### Производителност
- **≥3-10× ускорение** с Rust на горещи пътеки
- **~50-70% по-висока производителност** с оптимизации
- **~90-95% по-бързо** парсиране с кеширане
- **~40-60% по-бързо** за hot spots след JIT
- **~30-40% по-малко RAM** с memory оптимизации

### Качество
- ✅ Crash-free ≥99.9%
- ✅ Coverage ≥85% в критични модули
- ✅ CI/CD автоматизация
- ✅ Unicode поддръжка

</details>

---

**ЖАР** - Българският програмен език! 🇧🇬🚀
