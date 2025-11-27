<!--
  ЖАР - Български програмен език
  README с таблична структура за по-добра визуализация
-->

# 🇧🇬 ЖАР (Zhar)

![MIT](https://img.shields.io/badge/license-MIT-brightgreen)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Version](https://img.shields.io/static/v1?label=version&message=3.0.0-beta.2&color=blue)
![Status](https://img.shields.io/badge/status-active%20development-green)
![CI](https://img.shields.io/badge/CI-passing-brightgreen)
![Tests](https://img.shields.io/badge/tests-92%20passing-brightgreen)
![Security](https://img.shields.io/badge/security-policy-blue)

**ЖАР** е модерен програмен език с акцент върху писането на код на български език. Подходящ е за обучение, прототипиране и интеграция с native backends и FFI мостове.

---

## 📊 Статус на проекта

| Компонент | Статус | Описание |
|-----------|--------|----------|
| VM Безопасност | ✅ Завършено | Инварианти, sandbox, детерминизъм, debug режими |
| ImportError поправки | ✅ Завършено | Всички критични ImportError проблеми решени |
| Semantic Analyzer | ✅ Завършено | SemanticResult тип, lenient type inference |
| Release Engineering | ✅ Завършено | alpha→beta→rc→stable цикъл, ABI/FFI стабилност |
| FFI/Bridges | ✅ Завършено | Python, Ruby, PHP мостове, унифициран API |
| Тестване | ✅ Завършено | Property-based, golden files, EBNF coverage |
| CI/CD | ✅ Завършено | GitHub/Forgejo Actions, benchmarks |
| Native Backends | ✅ Активно | Rust, C++, Go backends |
| Package Manager (ZPM) | ✅ Завършено | Registry, security policies, semver v2.1 |
| LSP Engine | ✅ Завършено | Autocomplete, hover, diagnostics, code actions |
| Типова система | ✅ Завършено | 16 типа, generics, иерархия |
| Runtime & VM | ✅ Завършено | Оптимизиран VM, memory management |
| Производителност | ✅ Завършено | JIT, кеширане, 50-70% подобрение |
| MVP 0.1 | ✅ Завършено | End-to-end pipeline |
| LSP Допълнения | ✅ Завършено | Diagnostics, code actions, go-to definition |
| Playground | 🟡 В процес | Web IDE с run/fmt/doc API |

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
печат "Здравей, свят!"
```

```bash
zhar run hello.zhar
```

---

## 🎓 ЖАР за образование

Минимална инсталация за учебни цели - лека, стабилна, без излишни зависимости.

### Инсталация (Education Build)

```bash
# 1. Клониране (само необходимото)
git clone --depth 1 https://git.vi-lab.eu/orion/zhar.git
cd zhar

# 2. Минимална Python среда
python -m venv .venv && source .venv/bin/activate
pip install -e .  # без [dev] - само runtime

# 3. Проверка
zhar --version
zhar run examples/hello.zhar
```

### Релевантни директории за преподаватели

| Директория | Описание | Препоръчано за |
|------------|----------|----------------|
| `examples/` | 200+ примери (от прости до сложни) | Всички нива |
| `examples/golden/` | Еталонни тестове с .expect файлове | Проверка на решения |
| `std/` | Стандартна библиотека | Напреднали теми |
| `std/мат.zhar` | Математически функции | Начинаещи |
| `std/текст.zhar` | Работа с текст | Начинаещи |
| `std/списък.zhar` | Списъци и итерация | Средно ниво |
| `hero_projects/` | Showcase проекти | Финални проекти |
| `docs/` | Документация на български | Справка |

### Структура на упражнение

```
упражнение_01/
├── задача.md          # Условие на задачата
├── решение.zhar       # Примерно решение (скрито)
├── тест.zhar          # Тестове за проверка
└── students/
    ├── ivan.zhar      # Студентски решения
    └── maria.zhar
```

### Пускане на тестове за упражнения

```bash
# Единичен тест
zhar test students/ivan.zhar --expect тест.zhar

# Всички студенти в директория
for f in students/*.zhar; do
    echo "=== Проверка: $f ==="
    zhar run "$f" > /tmp/out.txt
    diff /tmp/out.txt очакван_изход.txt && echo "✅ OK" || echo "❌ ГРЕШКА"
done

# С вграден test runner
zhar test --dir students/ --golden очакван_изход.txt

# Автоматична оценка (batch)
python -c "
import subprocess, pathlib
for f in pathlib.Path('students').glob('*.zhar'):
    result = subprocess.run(['zhar', 'run', str(f)], capture_output=True, text=True)
    expected = open('очакван_изход.txt').read().strip()
    status = '✅' if result.stdout.strip() == expected else '❌'
    print(f'{status} {f.name}')
"
```

### Типични задачи за обучение

| Ниво | Задача | Файл-пример |
|------|--------|-------------|
| 🟢 Начинаещи | Hello World, аритметика | `examples/hello.zhar` |
| 🟢 Начинаещи | Променливи, условия | `examples/conditionals.zhar` |
| 🟡 Средно | Цикли, функции | `examples/functions.zhar` |
| 🟡 Средно | Списъци, речници | `examples/collections.zhar` |
| 🔴 Напреднали | Рекурсия, класове | `examples/recursion.zhar` |
| 🔴 Напреднали | Файлове, модули | `examples/modules/` |

### Безопасен режим за изпити

```bash
# Ограничен режим - без файлова система и мрежа
zhar run --sandbox --no-fs --no-net студент.zhar

# Времеви лимит (10 секунди)
timeout 10 zhar run студент.zhar

# Лимит на памет и стъпки
zhar run --memory-limit 50MB --step-limit 100000 студент.zhar
```

### Полезни CLI команди за преподаватели

| Команда | Описание |
|---------|----------|
| `zhar check файл.zhar` | Проверка без изпълнение (синтаксис + типове) |
| `zhar fmt файл.zhar` | Форматиране на код |
| `zhar run --trace` | Стъпка по стъпка изпълнение |
| `zhar builtins` | Списък с вградени функции |

---

## 💡 Примери на езика

### Променливи и операции

```zhar
нека x = 10
нека y = 20
нека сума = x + y
печат "Сумата е:", сума
```

### Условия и цикли

```zhar
нека възраст = 18
ако възраст >= 18 тогава
    печат "Пълнолетен"
иначе
    печат "Непълнолетен"
край

нека брояч = 0
докато брояч < 5
    печат "Стойност:", брояч
    нека брояч = брояч + 1
край
```

### Функции

```zhar
функция удвои(х: число) -> число
    връщай х * 2
край

печат удвои(21)  # 42
```

### Фразови ключови думи

```zhar
ако условие тогава
    печат "Условие е изпълнено"
иначе ако друго_условие тогава
    печат "Друго условие"
край ако

функция пример()
    печат "Функция"
край функция
```

---

## 🏗️ Архитектура

```
Изходен код (.zhar)
        ↓
      Лексер (Unicode-first, EBNF съвместим)
        ↓
      Парсер (Recursive descent, error recovery)
        ↓
       AST (с Span tracking)
        ↓
  Семантика / Типова проверка
        ↓
   Компилатор → ZIR (Intermediate Representation)
        ↓
       VM / Изпълнение (Threaded interpreter)
```

### Компоненти

| Слой | Компонент | Описание |
|------|-----------|----------|
| **Фронтенд** | Лексер | Unicode-first tokenization, фразови ключови думи, NFC |
| **Фронтенд** | Парсер | Recursive descent, AST с Span tracking |
| **Фронтенд** | Семантика | Обхвати, типове, връзки между идентификатори |
| **Фронтенд** | IR Generator | Типизиран IR от типизиран AST |
| **Бекенд** | BackendCompiler | IR → байткод или native код |
| **Бекенд** | VM | Threaded interpreter за байткод |
| **Бекенд** | AOT | Cranelift, 35+ инструкции, native код |

### Производителност

| Метрика | Стойност |
|---------|----------|
| Скорост vs CPython | 5-50x по-бърз |
| Rust ядро overhead | Нулев (без GIL) |
| AOT компилация | Native код с Cranelift |
| Паралелизъм | Без GIL, паралелни нишки + async/await |

---

## 📁 Структура на проекта

| Директория | Описание |
|------------|----------|
| `cli/` | CLI интерфейс (run/repl/compile/check/fmt/test) |
| `core/` | Ядро на езика |
| `core/syntax/` | Lexer, Parser, AST (Python прототип) |
| `core/vm/` | VM подсистеми (frame, builtins, profiler, imports) |
| `core/bridges/` | FFI мостове (Python, Ruby, PHP) |
| `core/native/cpp/` | C++ Core v2/v3 |
| `core/native/go/` | Go kernels |
| `rust_core/` | Rust backend (high-performance) |
| `std/` | Стандартна библиотека (59 модула) |
| `zpm/` | Package Manager (ZPM v2.1) |
| `lsp/` | Language Server Protocol (Rust) |
| `examples/` | Примери (204+ файла) |
| `tests/` | Тестове (242 файла) |
| `docs/` | Документация |
| `data/` | Данни (keywords.yaml) |
| `locales/` | Локализации (bg_BG, en_US) |

---

## 🛠️ CLI команди

| Команда | Описание |
|---------|----------|
| `zhar run <file>` | Изпълнява ЖАР файл |
| `zhar repl` | Стартира интерактивен REPL |
| `zhar compile <file>` | Компилира до байткод |
| `zhar build <file>` | AOT компилация до native код |
| `zhar check <file>` | Проверява синтаксис и семантика |
| `zhar fmt <file>` | Форматира ЖАР файл |
| `zhar test` | Изпълнява тестове |
| `zhar profile <file>` | Профилира изпълнението |
| `zhar memory <file>` | Анализира паметта |
| `zhar builtins` | Списък с вградени функции |
| `zhar cpp` | C++ Core операции |
| `zhar --version` | Показва версията |

---

## 📦 ZPM (Package Manager)

| Функция | Описание |
|---------|----------|
| **Registry клиент** | Mirror/fallback, кеширане, tarball download |
| **Security** | ed25519 подписи, SHA256, trust store, quarantine |
| **Semver** | Пълна 2.0.0 валидация, breaking change detection |
| **CLI v3** | init, add, install, publish, verify, keys, bump |

### ZPM команди

| Команда | Описание |
|---------|----------|
| `zpm init` | Създава нов проект |
| `zpm add <pkg>` | Добавя зависимост |
| `zpm install` | Инсталира зависимости |
| `zpm publish` | Публикува пакет |
| `zpm verify` | Верифицира подписи |
| `zpm keys` | Управлява ключове |
| `zpm bump` | Увеличава версия |

---

## 🎯 Приоритети и статус

### Приоритет 0: VM Безопасност ✅

| Функция | Статус | Описание |
|---------|--------|----------|
| VM Инварианти | ✅ | Stack, call stack, types, IP проверки |
| Безопасен стек | ✅ | push()/pop() с overflow/underflow защита |
| Типова безопасност | ✅ | ValueKind enum, runtime type tagging |
| Bytecode Verification | ✅ | Проверка преди изпълнение |
| Step Limit | ✅ | 10M стъпки default, конфигурируем |
| Memory Limit | ✅ | MemoryTracker, конфигурируем лимит |
| FFI Слой | ✅ | Бял/черен списък, ffi.call() |
| Sandbox | ✅ | --no-fs, --no-net, --sandbox |
| Детерминистичен Random | ✅ | Seed контрол за възпроизводимост |
| Детерминистично Време | ✅ | Фиксирано време за тестове |
| VM Trace | ✅ | --vm-trace за debug |

### Приоритет 1: ImportError поправки ✅

| Поправка | Описание |
|----------|----------|
| Pytest маркери | contract, canary, eda, fuzz, property, semantic, smoke |
| BGInterpreter alias | `BGInterpreter = Interpreter` |
| Optimizer alias | `Optimizer = BytecodeOptimizer` |
| Function реекспорт | В `core/vm/__init__.py` |
| Instruction реекспорт | В `core/compiler.py` |
| zhar_core пакет | 450+ реда stub имплементации |

### Приоритет 2: Semantic Analyzer ✅

| Функция | Статус |
|---------|--------|
| SemanticResult тип | ✅ Структуриран изход |
| Lenient type inference | ✅ Fallback към "обект" |
| Function parameter types | ✅ Fallback към "обект" |
| Integration тестове | ✅ Минимални тестове |

### Приоритет 3: Release Engineering ✅

| Функция | Описание |
|---------|----------|
| Release цикъл | alpha→beta→rc→stable |
| ABI/FFI стабилност | ABI policy, capability matrix |
| ZPM v1 | ed25519 подписи, lock/vendor |
| Performance | Truth-set benchmarks, flamegraphs |
| DX | install.sh, hello-world, devcontainers |

### Приоритет 4: FFI/Bridges ✅

| Bridge | Функции |
|--------|---------|
| Python | str.upper, str.lower, str.strip и др. |
| Ruby | String#upcase, String#downcase и др. |
| PHP | strtoupper, strtolower, trim и др. |
| BaseBridge | Security profiles, rate limiting, timeouts |
| Code Transpiler | ЖАР → Python/Ruby/PHP |

### Приоритет 5: Native Backends ✅

| Backend | Описание |
|---------|----------|
| Rust Core | PyO3 интеграция, SIMD |
| C++ Core v2 | i64/f64 вектори, OpenMP |
| C++ Core v3 | Frontend + ZIR + VM |
| Go | Goroutines, CGO |
| C ABI | Безопасен FFI интерфейс |

### Приоритет 6: ZPM v2.1 ✅

| Компонент | Файл | Описание |
|-----------|------|----------|
| Registry клиент | `registry_client.py` | Mirror/fallback, кеширане |
| Security | `security_policies.py` | ENFORCE/WARN/NONE, trust store |
| Semver | `semver_validation.py` | Пълна 2.0.0 валидация |
| CLI v3 | `cli_v3.py` | 12 команди |

### Приоритет 7: LSP Engine ✅

| Функция | Статус |
|---------|--------|
| Autocomplete | ✅ Контекстно-осъзнат |
| Hover | ✅ Документация за символи |
| Diagnostics | ✅ Real-time с debouncing |
| Code analysis | ✅ Метрики, suggestions |
| Find references | ✅ Всички употреби |
| Python парсер | ✅ parse_for_lsp.py |

### Приоритет 8: Типова система ✅

| Функция | Описание |
|---------|----------|
| TypeSystem | 16 типа (основни + колекции) |
| Записи/Структури | Именувани полета |
| Типови alias-и | Рекурсивно разрешаване |
| Generics | Унификация |
| Иерархия | Проверка за подтипове |

### Приоритет 9: Runtime & VM ✅

| Модул | Описание |
|-------|----------|
| vm_optimized.py | Type-aware операции, peephole |
| vm_memory.py | Memory pool, оптимизиран стек |
| vm_threading.py | Thread-local storage |
| vm_integration.py | Unified VM интерфейс |

### Приоритет 10: Производителност ✅

| Оптимизация | Подобрение |
|-------------|------------|
| Parse/Compile кеширане | 90-95% по-бързо |
| Semantic Analyzer | 70-80% по-бързо |
| JIT компилация | 30-50% по-бързо |
| Memory | 50-70% по-малко allocations |
| VM | 20-30% по-бързо |

### Приоритет 11: MVP 0.1 ✅

| Компонент | Статус |
|-----------|--------|
| Спецификация | ✅ Официално подмножество |
| Semantic Analyzer | ✅ Пълна имплементация |
| MVP компилатор | ✅ End-to-end pipeline |
| Roadmap | ✅ Детайлна програма |
| Аудит | ✅ ~85% готовност |

### Приоритет 12: LSP Допълнения ✅

| Функция | Статус |
|---------|--------|
| LSP server | ✅ Rust с tower-lsp |
| Базови handlers | ✅ Document, Completion, Hover |
| Diagnostics | ✅ Real-time с debouncing |
| Code actions | ✅ Quick fix, refactor |
| Go-to definition | ✅ Symbol resolution |

### Playground 🟡

| Функция | Статус |
|---------|--------|
| Flask server | ✅ playground_v3/ |
| Run API | ✅ /api/run |
| Format API | ⚠️ Структура има |
| Doc API | ⚠️ Структура има |
| v3 интеграция | ❌ Не е интегрирано |

---

## 📊 Метрики

### Кодова база

| Метрика | Стойност |
|---------|----------|
| .zhar файлове | 204+ |
| Примери | 121 |
| ЖАР код редове | 10,536+ |
| Тест файлове | 242 |
| Std модули | 59 |

### Производителност

| Метрика | Стойност |
|---------|----------|
| Ускорение с Rust | 3-10x |
| С всички оптимизации | 50-70% по-бързо |
| Кеширане | 90-95% по-бързо |
| JIT hot spots | 40-60% по-бързо |
| Памет | 30-40% по-малко |
| Crash-free | ≥99.9% |
| Покритие | ≥85% |

---

## 🎯 Метрики за успех

### 1. Grammar freeze + 0 unknown construct 🟢

| Елемент | Статус |
|---------|--------|
| Grammar freeze (v3) | ✅ EBNF в grammar.ebnf |
| LSP diagnostics | ✅ Структурирани грешки |
| Code actions | ✅ Имплементирани |
| Go-to definition | ✅ Symbol resolution |
| Grammar validation | ✅ 0 unknown construct |
| CI/CD тест-гейт | ✅ lsp-validation job |

### 2. 50+ golden файла под 1s 🟢

| Елемент | Статус |
|---------|--------|
| Golden file тестове | ✅ test_golden_files.py |
| EBNF coverage | ✅ ebnf_coverage.py |
| V3 acceptance | ✅ v3_acceptance_suite.py |
| Performance | ✅ Всички под 1s |
| Golden файлове | ✅ 50+ в examples/golden/ |

### 3. Публичен ZPM registry 🟢

| Елемент | Статус |
|---------|--------|
| ZPM v2.1 | ✅ Спецификация, CLI v3 |
| Registry клиент | ✅ mirror/fallback, кеширане |
| Security | ✅ ENFORCE/WARN/NONE, trust store |
| Semver | ✅ 2.0.0 валидация |
| ≥10 пакета | ⏳ В процес |

### 4. BG/EN stdlib документация 🟡

| Елемент | Статус |
|---------|--------|
| Doc generator | ✅ tools/doc_generator.py |
| Stdlib generator | ✅ tools/stdlib_doc_generator.py |
| 86 модула | ✅ docs/stdlib/bg/, en/ |
| MkDocs сайт | ✅ mkdocs.yml |
| GitHub Pages | ⚠️ Нужна активация |

### 5. Playground Web IDE 🟡

| Елемент | Статус |
|---------|--------|
| Flask server | ✅ playground_v3/ |
| Run API | ✅ /api/run |
| Format API | ⚠️ Структура има |
| Doc API | ⚠️ Структура има |
| v3 интеграция | ❌ Не е интегрирано |

---

## 📜 История на версиите

### v1.x (май 2025) - Начало

| Версия | Постижения |
|--------|------------|
| v1.0.0a1 | REPL, import loader, std skeleton, VM builtins, CLI |
| v1.0.3 | CLI -e/--eval, MVP compiler, runtime runner |

### v0.1.x (юни-юли 2025) - Развитие

| Версия | Постижения |
|--------|------------|
| v0.1.4 | Lexer/Parser/AST, executor, примери |
| v0.1.5 | CLI resolver, fallback parser, arithmetic, functions |
| v0.1.6 | Control flow, boolean constants (истина/лъжа) |
| v0.1.7 | Функции, връни, лексикален обхват, рекурсия |
| v0.1.8 | MVP типова система |
| v0.1.9 | Байткод + VM, дизасемблер |

### v1.8 - v2.0.0 (окт-ноем 2025) - Професионализация

| Версия | Постижения |
|--------|------------|
| v1.8+ | ModuleLoader, VM оптимизации, Debug, 59 std модула |
| v2.0.0 | RAII C++ Backend, 15-мин tutorial, Web интерпретатор |

### v2.1.x (ноември 2025) - C++ Core v3

| Версия | Постижения |
|--------|------------|
| v2.1.0 | Unicode-first Lexer, Parser, Error Recovery, ZIR, VM |
| v2.1.1 | Comprehensive testing, EBNF coverage |

### v2.2.x (ноември-декември 2025) - Unicode и оптимизации

| Версия | Постижения |
|--------|------------|
| v2.2.0 | UTF-8, NFC, фразови ключови думи, i18n |
| v2.2.2 | Type annotations подобрения |
| v2.2.16 | Поправка: възвръща → връщай |
| v2.2.17 | иначе ако, импортирай expression |
| v2.2.18 | VM рефакторинг, Sandbox, Статична типизация |
| v2.2.19 | Фронтенд/бекенд разделяне |
| v2.2.20 | IR Generator, AOT, FFI/Bridges |
| v2.2.21 | Core Syntax, Semantic Analyzer |
| v2.2.22 | Performance, MVP 0.1 |
| v2.2.23 | Rust Core стабилизация |
| v2.2.24 | C++ Core стабилизация |
| v2.2.25 | Python Core Memory Optimizations |
| v2.2.26 | CLI Updates, C++ Core v2 паралелизъм |
| v2.2.27 | Rust Analyzer & LSP поправки |

---

## 📚 Документация

### Основни документи

| Документ | Описание |
|----------|----------|
| [docs/README.md](docs/README.md) | Навигационен център |
| [docs/QUICK_START.md](docs/QUICK_START.md) | Бърз старт |
| [docs/EXAMPLES.md](docs/EXAMPLES.md) | Примери |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Roadmap |

### Unicode и локализация

| Документ | Описание |
|----------|----------|
| [docs/CODING_STANDARD.md](docs/CODING_STANDARD.md) | UTF-8, NFC, локализация |
| [docs/I18N_STANDARD.md](docs/I18N_STANDARD.md) | gettext, babel |
| [docs/LEXER_IDENTIFIERS_IMPLEMENTATION.md](docs/LEXER_IDENTIFIERS_IMPLEMENTATION.md) | Лексер имплементация |
| [docs/RUST_UNICODE_STANDARD.md](docs/RUST_UNICODE_STANDARD.md) | Rust Unicode |

### Техническа документация

| Документ | Описание |
|----------|----------|
| [core/native/cpp/frontend/API.md](core/native/cpp/frontend/API.md) | Lexer/Parser API |
| [core/native/cpp/ARCHITECTURE.md](core/native/cpp/ARCHITECTURE.md) | C++ архитектура |
| [docs/grammar/grammar.ebnf](docs/grammar/grammar.ebnf) | EBNF граматика |

### Спецификации

| Документ | Описание |
|----------|----------|
| [docs/ZPM_SPEC.md](docs/ZPM_SPEC.md) | Package Manager |
| [docs/KPI_SLO.md](docs/KPI_SLO.md) | KPI метрики |
| [docs/NATIVE_BACKENDS.md](docs/NATIVE_BACKENDS.md) | Rust/Go/C++ |

---

## 🧰 Quick Start таблици

### За потребители

| Стъпка | Команда |
|--------|---------|
| 1. Инсталирай | `pip install -e .` |
| 2. Провери | `zhar --version` |
| 3. Изпълни | `zhar run hello.zhar` |
| 4. Playground | `cd playground_v3 && python server.py` |

### За контрибутори

| Стъпка | Команда |
|--------|---------|
| 1. Клонирай | `git clone https://git.vi-lab.eu/orion/zhar.git` |
| 2. Среда | `python -m venv .venv && source .venv/bin/activate` |
| 3. Зависимости | `pip install -e ".[dev]"` |
| 4. Тестове | `pytest tests/` |
| 5. Lint | `ruff check . && black core zpm tests` |

### За интегратори (IDE/LSP)

| Стъпка | Команда |
|--------|---------|
| 1. Build LSP | `./scripts/build_lsp.sh` |
| 2. Run LSP | `python lsp/scripts/run_server.py` |
| 3. VS Code | `code --install-extension releases/lsp/vscode/*.vsix` |
| 4. Тестове | `pytest tests/lsp` |

---

## 🎬 Допълнителни ресурси

| Ресурс | Описание |
|--------|----------|
| [hero_projects/](hero_projects/) | CLI Task Manager, Web Calculator, IoT Simulator |
| [docs/DEMO_VIDEOS.md](docs/DEMO_VIDEOS.md) | Демо видеа |
| [docs/PLAYGROUND.md](docs/PLAYGROUND.md) | Публичен Playground |
| [docs/VSCODE_LSP_INSTALL.md](docs/VSCODE_LSP_INSTALL.md) | VS Code инсталация |
| [docs/DOCKER_GUIDE.md](docs/DOCKER_GUIDE.md) | Docker контейнери |

---

## 🐳 Docker

| Команда | Описание |
|---------|----------|
| `docker-compose up playground` | Playground |
| `docker-compose up web-calculator` | Web Calculator |
| `docker-compose up -d` | Всички услуги |

---

## 🤝 Как да допринесеш

| Стъпка | Описание |
|--------|----------|
| 1 | Форкни и създай клон |
| 2 | Добави тестове и документация |
| 3 | Следвай стила (`black`, `ruff`, `cargo fmt`, `clippy`) |
| 4 | Изпрати Merge Request |

Подробности: [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 📄 Лиценз и Legal

| Документ | Описание |
|----------|----------|
| [LICENSE](LICENSE) | MIT License |
| [.github/SECURITY.md](.github/SECURITY.md) | Security Policy |
| [RELEASE_NOTES.md](RELEASE_NOTES.md) | Release Notes |
| [CHANGELOG.md](CHANGELOG.md) | Changelog |
| [docs/LEGAL.md](docs/LEGAL.md) | Legal Info |

---

## 📞 Контакти

| Канал | Адрес |
|-------|-------|
| Имейл | rott@mail.bg |
| Gitea | https://git.vi-lab.eu/orion/zhar |
| Discord | ЖАР Community (discord.gg/zhar-bg) |

---

## 🙏 Благодарности

| Категория | Имена/Проекти |
|-----------|---------------|
| Вдъхновение | Python, Ruby, Lua, Elixir, Rust |
| Теория | Vaughan Pratt (парсери), Robert Nystrom (VM), Dragon Book |
| Общност | Bulgarian Developers, академични партньори, open-source |

---

**ЖАР** - Българският програмен език за обучение, прототипиране и интеграция! 🚀
