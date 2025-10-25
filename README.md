# ЖАР — български програмен език (ядро + CLI)

**Версия на ръководството:** v0.1-α  
**Целева версия на ЖАР:** 0.1.x (ядро + CLI)  
**Минимални изисквания:** Python ≥ 3.10, pip ≥ 22, git (по избор).

---

## Съдържание
- [Какво получавате](#какво-получавате)
- [Подготовка на средата](#подготовка-на-средата)
- [Инсталация (editable режим)](#инсталация-editable-режим)
- [Бърз тест (Hello, ЖАР!)](#бърз-тест-hello-жар)
- [Linux: детайли](#linux-детайли)
- [Windows: детайли](#windows-детайли)
- [Структура на проекта](#структура-на-проекта)
- [Чести грешки](#чести-грешки)
- [Деинсталация / преинсталация](#деинсталация--преинсталация)
- [Проверка и диагностика](#проверка-и-диагностика)
- [Следващи стъпки](#следващи-стъпки)
- [Лиценз](#лиценз)

---

## Какво получавате

- **CLI входна точка:** `zhar` → стартира интерпретатора/ранъра.  
  Дефинира се в `pyproject.toml`:
  ```toml
  [project.scripts]
  zhar = "cli.zhar:main"
  ```
- **Пакетна структура (референция):** `cli/`, `core/`, `objects/`, `std/`, `tool/` (`std/**/*.zhar` като пакетни данни).
- **Статус:** минимален компилатор/ранър; работещи конструкции от вида `Печат("...")` (smoke test).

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
