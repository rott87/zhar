Живко, ето **обновения лист до 0.1-3** – синхронизиран с това, което току-що изградихме: **версия 0.1.3**, MVP компилатор за `Печат("…")`, разделен `runtime`, и **CLI с `-e/--eval` и `-v/--version`**. Даденото по-долу е готово за поставяне в README/ръководство.

---

# ЖАР — български програмен език (ядро + CLI)

**Версия на ръководството:** v0.1-α (актуализирано до 0.1-3)
**Целева версия на ЖАР:** 0.1.3 (ядро + CLI, MVP)
**Минимални изисквания:** Python ≥ 3.10, pip ≥ 22, git (по избор)

## Какво получавате (0.1-3)

* **CLI входна точка**: `zhar` – стартира интерпретатора/ранъра.
  Дефинира се в `pyproject.toml`:

  ```toml
  [project.scripts]
  zhar = "cli.zhar:main"
  ```
* **CLI опции (ново в 0.1-3):**

  * `zhar FILE.zhar` – изпълнява файл
  * `zhar -e 'Печат("OK")'` / `--eval` – изпълнява подаден код като низ
  * `zhar -v` / `--version` – показва версията
* **MVP компилатор**: поддържа конструкции от вида `Печат("...")` (regex-базиран).
* **Разделен runtime**: изпълнение от `core/runtime/runner.py` (`run_file`, `run_source`).
* **Чисти артефакти**: `.gitignore` включва `build/`, `dist/`, `*.egg-info/`, `__pycache__/`, `.pytest_cache/`, `.venv/`.

## Подготовка на средата

**Проверка на Python**

```bash
python3 --version      # Linux / macOS
python --version       # Windows (PowerShell)
```

**Създаване на изолирана среда (препоръчително)**

**Linux**

```bash
cd /път/към/zhar
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip wheel
```

**Windows (PowerShell)**

```powershell
cd C:\path\to\zhar
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip wheel
# при проблем с активиране:
# Set-ExecutionPolicy -Scope CurrentUser RemoteSigned   # (админ), после нов прозорец
```

## Инсталация (editable режим)

Editable режимът позволява промените по изходния код да се отразяват веднага.

**От локален източник**

```bash
pip uninstall -y zhar || true
pip install -e .
```

**Директно от Git (пример)**

```bash
pip install -e "git+https://<вашия-репо-URL>#egg=zhar"
```

Заменете `<вашия-репо-URL>` с реалния адрес на Forgejo/GitLab.

## Бърз тест (Hello, ЖАР!)

**Файл:**

```bash
printf 'Печат("Здравей, ЖАР!")\n' > examples/hello.zhar
```

**Стартиране:**

```bash
zhar examples/hello.zhar
# Очаквано: Здравей, ЖАР!
```

**Алтернатива (без инсталиран скрипт, ако PATH/venv са проблем):**

```bash
python -m cli.zhar examples/hello.zhar
```

**Еднолинеен тест (ново):**

```bash
zhar -e 'Печат("OK")'
# Очаквано: OK
```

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
При активирано venv командата `zhar` е достъпна. За `--user` инсталация добавете `~/.local/bin` към PATH.
**UTF-8 локал**
За коректна кирилица:

```bash
export LC_ALL=bg_BG.UTF-8
export LANG=bg_BG.UTF-8
```

(ако локалът е наличен)

## Windows: детайли

**Инструменти**
Python от официалния сайт (маркирайте „Add Python to PATH“), PowerShell/WT.

**Кодировка на конзолата (по желание)**

```powershell
chcp 65001
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::UTF8
```

**Стартиране**

```powershell
.venv\Scripts\Activate.ps1
zhar .\examples\hello.zhar
```

## Структура на проекта (към 0.1-3, минимална)

```
zhar/
  pyproject.toml
  README.md
  .gitignore
  cli/
    zhar.py
  core/
    __init__.py        # може да е празен
    compiler.py        # MVP компилатор: Печат("...")
    runtime/
      __init__.py      # export: run_file, run_source
      builtins.py      # {"Печат": print}
      runner.py        # run_file(), run_source()
  examples/
    hello.zhar
  test/
    test_vm.py         # опционален pytest smoke-тест
```

**Минимален `pyproject.toml` (актуализиран за 0.1.3)**

```toml
[project]
name = "zhar"
version = "0.1.3"
description = "ЖАР — български програмен език (ядро + CLI)"
readme = "README.md"
requires-python = ">=3.10"
authors = [{ name = "Живко Георгиев" }]
license = { text = "MIT" }

[project.scripts]
zhar = "cli.zhar:main"

[tool.setuptools]
packages = ["core", "core.runtime", "cli"]
```

> Забележка: в 0.1-3 **нямаме** активни `objects/`, `std/`, `tool/`. Ще се върнат с разширяването след 0.1-4+.

**.gitignore (минимум, 0.1-3)**

```
__pycache__/
*.pyc
*.pyo
*.pyd
*.egg-info/
dist/
build/
.pytest_cache/
.venv/
pyproject.toml.bak
```

## Чести грешки

**`zhar: command not found` / `not recognized`**
Активирайте venv **или** добавете `.venv/bin` (Linux) / `.venv\Scripts` (Windows) към PATH. При нужда изпълнете `python -m cli.zhar ...`.

**`ModuleNotFoundError: No module named 'core'`**
Стартирате извън корена или `pip install -e .` е пропаднал. Проверете структурата и `packages` в `[tool.setuptools]`.

**Кодировка (кирилица)**
Уверете се, че терминалът е в UTF-8 (виж секциите Linux/Windows).

**Артефакти в Git (`build/`, `dist/`, `*.egg-info/`)**
Трябва да са в `.gitignore`. Ако вече са tracked:

```bash
git rm -r --cached build dist *.egg-info
git commit -m "cleanup: drop tracked build artifacts"
```

**SSH/remote (Forgejo)**

* Грешен remote URL → използвайте точния (пример с порт 2222):
  `ssh://git@git.vi-lab.eu:2222/orion/zhar.git`
* `Permission denied (publickey)` → добавете публичния ключ в профила си.

## Деинсталация / преинсталация

```bash
pip uninstall -y zhar
pip install -e .
```

## Проверка и диагностика

```bash
zhar -v
python -c "import sys; print(sys.executable)"
pip show zhar
pip list | grep zhar
```

## Следващи стъпки (план 0.1-4 → 0.1-x)

* Въвеждане на **лексер** (token stream) и **AST** (`PrintStmt`, `StringLiteral`), изпълнение върху AST.
* Разширяване на **builtins** отвъд `Печат`.
* Тестово покритие, `pre-commit` (ruff/black), CI (Forgejo Actions/GitLab CI).
* Връщане/реорганизация на `objects/`, `std/`, `tool/` когато има нужда.

## Лиценз

Проектът е под **MIT** (вижте `LICENSE`).

---

Ако искаш, ще го изведа и като готов **`README.md` patch** или директен файл за копиране 1:1.
