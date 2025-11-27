# 🇧🇬 ЖАР (Zhar)

![MIT](https://img.shields.io/badge/license-MIT-brightgreen)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Version](https://img.shields.io/static/v1?label=version&message=3.0.0-beta.2&color=blue)
![Status](https://img.shields.io/badge/status-stable-green)
![Tests](https://img.shields.io/badge/tests-92%20passing-brightgreen)

**ЖАР** е модерен програмен език с българска синтактика. Подходящ за обучение, прототипиране и професионална разработка.

---

## 📋 Съдържание

1. [Инсталация](#-инсталация)
2. [Hello World](#-hello-world)
3. [CLI команди](#-cli-команди)
4. [Примери](#-примери-на-езика)
5. [ZPM (Package Manager)](#-zpm-package-manager)
6. [За образование](#-жар-за-образование)
7. [Архитектура](#-архитектура)
8. [Документация](#-документация)
9. [Статус на проекта](#-статус-на-проекта)

---

## 🚀 Инсталация

### Вариант 1: Стандартна инсталация

```bash
# 1. Клониране
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# 2. Python среда
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# 3. Инсталация
pip install -e ".[dev]"

# 4. Проверка
zhar --version
```

### Вариант 2: Минимална инсталация (за образование)

```bash
git clone --depth 1 https://git.vi-lab.eu/orion/zhar.git
cd zhar
python -m venv .venv && source .venv/bin/activate
pip install -e .  # без dev зависимости
zhar --version
```

### Вариант 3: Docker

```bash
docker-compose up playground
# Отвори http://localhost:5000
```

### Системни изисквания

| Компонент | Минимум | Препоръчително |
|-----------|---------|----------------|
| Python | 3.10+ | 3.11+ |
| RAM | 512 MB | 2 GB |
| Disk | 100 MB | 500 MB |
| OS | Linux, macOS, Windows | Linux |

---

## 👋 Hello World

### Създай файл `hello.zhar`:

```zhar
печат "Здравей, свят!"
```

### Изпълни:

```bash
zhar run hello.zhar
```

### Изход:

```
Здравей, свят!
```

---

## 🛠️ CLI команди

### Основни команди

| Команда | Описание | Пример |
|---------|----------|--------|
| `zhar run <file>` | Изпълнява файл | `zhar run hello.zhar` |
| `zhar repl` | Интерактивен режим | `zhar repl` |
| `zhar check <file>` | Проверка без изпълнение | `zhar check app.zhar` |
| `zhar fmt <file>` | Форматиране | `zhar fmt код.zhar` |
| `zhar test` | Изпълнява тестове | `zhar test` |
| `zhar --version` | Показва версия | `zhar --version` |

### Разширени команди

| Команда | Описание |
|---------|----------|
| `zhar compile <file>` | Компилира до байткод |
| `zhar build <file>` | AOT компилация |
| `zhar profile <file>` | Профилиране |
| `zhar memory <file>` | Анализ на паметта |
| `zhar builtins` | Вградени функции |

### Флагове за безопасност

```bash
zhar run --sandbox app.zhar          # Изолиран режим
zhar run --no-fs app.zhar            # Без файлова система
zhar run --no-net app.zhar           # Без мрежа
zhar run --memory-limit 50MB app.zhar # Лимит памет
zhar run --step-limit 100000 app.zhar # Лимит стъпки
```

---

## 💡 Примери на езика

### Променливи

```zhar
нека име = "Иван"
нека възраст = 25
нека активен = истина

печат "Здравей,", име
```

### Условия

```zhar
нека възраст = 18

ако възраст >= 18 тогава
    печат "Пълнолетен"
иначе
    печат "Непълнолетен"
край
```

### Цикли

```zhar
# while цикъл
нека i = 0
докато i < 5
    печат i
    нека i = i + 1
край

# for цикъл
за x в [1, 2, 3, 4, 5]
    печат x * 2
край
```

### Функции

```zhar
функция факториел(n: число) -> число
    ако n <= 1 тогава
        връщай 1
    край
    връщай n * факториел(n - 1)
край

печат факториел(5)  # 120
```

### Класове

```zhar
клас Точка
    функция нов(x: число, y: число)
        моя.x = x
        моя.y = y
    край
    
    функция разстояние() -> число
        връщай (моя.x ** 2 + моя.y ** 2) ** 0.5
    край
край

нека т = Точка(3, 4)
печат т.разстояние()  # 5.0
```

### Работа с файлове

```zhar
# Четене
нека съдържание = файл.прочети("data.txt")
печат съдържание

# Писане
файл.запиши("output.txt", "Резултат: 42")
```

---

## 📦 ZPM (Package Manager)

### Команди

| Команда | Описание |
|---------|----------|
| `zpm init` | Създава нов проект |
| `zpm add <pkg>` | Добавя зависимост |
| `zpm remove <pkg>` | Премахва зависимост |
| `zpm install` | Инсталира от lock файл |
| `zpm publish` | Публикува пакет |
| `zpm search <query>` | Търси пакети |
| `zpm verify` | Проверява подписи |

### Пример: Създаване на проект

```bash
# Създай проект
zpm init моят_проект
cd моят_проект

# Добави зависимост
zpm add мат@^1.0.0

# Инсталирай
zpm install

# Изпълни
zhar run main.zhar
```

### zhar.toml

```toml
[package]
name = "моят_проект"
version = "1.0.0"
authors = ["Иван Петров <ivan@example.com>"]

[dependencies]
мат = "^1.0.0"
json = "^2.0.0"
```

---

## 🎓 ЖАР за образование

### Инсталация за учебни цели

```bash
git clone --depth 1 https://git.vi-lab.eu/orion/zhar.git
cd zhar
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

### Директории за преподаватели

| Директория | Описание |
|------------|----------|
| `examples/` | 200+ примери |
| `examples/golden/` | Еталонни тестове |
| `std/` | Стандартна библиотека |
| `hero_projects/` | Демо проекти |

### Проверка на студентски решения

```bash
# Единичен тест
zhar run student.zhar > output.txt
diff output.txt expected.txt

# Безопасен режим за изпити
zhar run --sandbox --no-fs --no-net student.zhar
timeout 10 zhar run student.zhar
```

### Примерни задачи по нива

| Ниво | Теми |
|------|------|
| 🟢 Начинаещи | Hello World, аритметика, променливи |
| 🟡 Средно | Условия, цикли, функции, списъци |
| 🔴 Напреднали | Рекурсия, класове, файлове, модули |

---

## 🏗️ Архитектура

```
Изходен код (.zhar)
        ↓
    Лексер (UTF-8, NFC)
        ↓
    Парсер (Recursive descent)
        ↓
      AST
        ↓
  Type Checker
        ↓
      ZIR
        ↓
  ┌────┴────┐
  ▼         ▼
Python   Rust/C++
  VM      Backend
```

### Компоненти

| Компонент | Път | Технология |
|-----------|-----|------------|
| Python Core | `core/` | Python 3.11+ |
| Rust Core | `rust_core/` | Rust + PyO3 |
| C++ Core | `core/native/cpp/` | C++17 |
| LSP | `lsp/` | Rust + tower-lsp |
| ZPM | `zpm/` | Python |
| CLI | `cli/` | Python + Click |

---

## 📁 Структура на проекта

```
zhar/
├── cli/              # CLI интерфейс
├── core/             # Python ядро
│   ├── syntax/       # Lexer, Parser, AST
│   ├── vm/           # Virtual Machine
│   └── bridges/      # FFI мостове
├── rust_core/        # Rust backend
├── lsp/              # Language Server
├── zpm/              # Package Manager
├── std/              # Стандартна библиотека (88 модула)
├── examples/         # Примери (200+ файла)
├── tests/            # Тестове
└── docs/             # Документация (450+ файла)
```

---

## 📚 Документация

| Документ | Описание |
|----------|----------|
| [ECOSYSTEM.md](ECOSYSTEM.md) | Архитектура на екосистемата |
| [STABILITY_MATRIX.md](STABILITY_MATRIX.md) | Матрица за стабилност |
| [docs/QUICK_START.md](docs/QUICK_START.md) | Бърз старт |
| [docs/EXAMPLES.md](docs/EXAMPLES.md) | Примери |
| [docs/ZPM_SPEC.md](docs/ZPM_SPEC.md) | ZPM спецификация |
| [docs/grammar/grammar.ebnf](docs/grammar/grammar.ebnf) | EBNF граматика |

---

## 📊 Статус на проекта

| Компонент | Статус |
|-----------|--------|
| Език (Lexer/Parser/VM) | ✅ Stable |
| Type System | ✅ Stable |
| CLI | ✅ Stable |
| ZPM | ✅ Stable v2.1 |
| LSP | ✅ Stable |
| Rust Core | ✅ Stable |
| Playground | ⚠️ Beta |
| Registry | ⚠️ Beta |

### Производителност

| Метрика | Стойност |
|---------|----------|
| vs CPython | 5-50x по-бърз |
| С кеширане | 90-95% по-бързо |
| Памет | 30-40% по-малко |

---

## 🤝 Принос

```bash
# 1. Форкни и клонирай
git clone https://git.vi-lab.eu/YOUR_USER/zhar.git

# 2. Създай branch
git checkout -b feature/моята-функция

# 3. Направи промени и тестове
pytest tests/

# 4. Lint
ruff check . && black core zpm tests

# 5. Commit и push
git commit -m "feat: добавена нова функция"
git push origin feature/моята-функция
```

---

## 📞 Контакти

| Канал | Адрес |
|-------|-------|
| Git | https://git.vi-lab.eu/orion/zhar |
| Email | rott@mail.bg |
| Discord | ЖАР Community |

---

## 📄 Лиценз

MIT License - вижте [LICENSE](LICENSE)

---

**ЖАР** - Българският програмен език! 🇧🇬🔥
