# Git Workflow за ЖАР

## Бърз преглед

```bash
# Проверка на статус
git status

# Добавяне на файлове
git add .                    # Всички файлове
git add file.py              # Конкретен файл
git add folder/              # Цяла директория

# Commit
git commit -m "Кратко описание"

# Push към Gitea
git push origin main

# Pull от Gitea
git pull origin main
```

## Пълен workflow

### 1. Проверка на текущи промени

```bash
git status --short           # Кратък преглед
git diff                     # Преглед на промени
git diff --staged            # Преглед на staged промени
```

### 2. Добавяне на промени

```bash
# Добавяне по категории (препоръчително)
git add README.md CONTRIBUTING.md docs/
git add cli/ core/ std/
git add tests/ examples/
git add .gitignore pyproject.toml

# Или всичко наведнъж
git add .
```

### 3. Commit с добро съобщение

**Формат (Conventional Commits):**
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Типове:**
- `feat`: Нова функция
- `fix`: Поправка на бъг
- `docs`: Документация
- `style`: Форматиране
- `refactor`: Рефакторинг
- `perf`: Производителност
- `test`: Тестове
- `chore`: Maintenance

**Примери:**
```bash
# Кратък commit
git commit -m "feat: добави нова функция X"

# Детайлен commit
git commit -m "feat: добави типова проверка

- Имплементирана унификация на типове
- Добавени тестове за edge cases
- Обновена документация

Closes #123"
```

### 4. Push към Gitea

```bash
# Standard push
git push origin main

# Force push (ВНИМАНИЕ: използвай само ако си сигурен!)
git push -f origin main

# Push с tags
git push origin main --tags
```

### 5. Pull от Gitea

```bash
# Standard pull
git pull origin main

# Pull with rebase
git pull --rebase origin main
```

## Полезни команди

### Информация

```bash
# Лог на commits
git log --oneline           # Кратък лог
git log --oneline -10       # Последни 10 commits
git log --graph --all       # Графичен преглед

# Remotes
git remote -v               # Списък на remotes
git remote show origin      # Детайли за origin

# Branches
git branch                  # Локални клонове
git branch -a               # Всички клонове (вкл. remote)
```

### Undo операции

```bash
# Unstage файл
git reset HEAD file.py

# Отмяна на промени в файл
git checkout -- file.py

# Отмяна на последния commit (запазва промените)
git reset --soft HEAD~1

# Отмяна на последния commit (изтрива промените)
git reset --hard HEAD~1
```

### Tags (версиониране)

```bash
# Създаване на tag
git tag v0.2.0
git tag -a v0.2.0 -m "Version 0.2.0: Унифицирана stdlib"

# Push на tags
git push origin --tags

# Списък на tags
git tag -l
```

### Stash (временно съхранение)

```bash
# Запази промени временно
git stash

# Върни запазените промени
git stash pop

# Списък на stash-овете
git stash list
```

## .gitignore

Актуалният `.gitignore`:

```gitignore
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

# zharlibs/ е само за vendored зависимости
zharlibs/*
!zharlibs/.gitkeep
```

## Gitea Specifics

**URL:** https://git.vi-lab.eu/orion/zhar

**Клониране:**
```bash
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar
```

**SSH Setup (за по-бърз push без парола):**

1. Генерирай SSH ключ (ако нямаш):
   ```bash
   ssh-keygen -t ed25519 -C "your.email@example.com"
   ```

2. Добави публичния ключ в Gitea:
   - Отвори https://git.vi-lab.eu/user/settings/keys
   - Копирай съдържанието на `~/.ssh/id_ed25519.pub`
   - Paste и save

3. Промени remote на SSH:
   ```bash
   git remote set-url origin git@git.vi-lab.eu:orion/zhar.git
   ```

4. Тествай:
   ```bash
   ssh -T git@git.vi-lab.eu
   ```

## Collaboration Workflow

### Работа с branches

```bash
# Създай нов branch
git checkout -b feature/my-feature

# Промени
git add .
git commit -m "feat: работа по feature X"

# Push branch
git push origin feature/my-feature

# Merge в main (след code review)
git checkout main
git merge feature/my-feature
git push origin main

# Изтрий branch след merge
git branch -d feature/my-feature
git push origin --delete feature/my-feature
```

### Pull Request в Gitea

1. Push на branch
2. Отвори Gitea repo
3. Натисни "New Pull Request"
4. Избери source и target branches
5. Попълни описание
6. Submit за review

## Често срещани грешки

### "Nothing to commit"

Няма staged промени. Добави файлове с `git add`.

### "Merge conflict"

```bash
# Виж conflicted файлове
git status

# Редактирай файловете и премахни конфликтните маркери
# После:
git add <conflicted-file>
git commit
```

### "Push rejected"

Remote има по-нови commits:

```bash
git pull origin main
# Реши конфликти ако има
git push origin main
```

### "Detached HEAD"

```bash
# Върни се към branch
git checkout main
```

## Best Practices

1. ✅ **Commit често** — Малки, логически commits
2. ✅ **Ясни съобщения** — Conventional Commits формат
3. ✅ **Pull преди Push** — Винаги `git pull` първо
4. ✅ **Test преди Commit** — `pytest` преди commit
5. ✅ **Review промените** — `git diff` преди commit
6. ✅ **Branching** — Feature branches за нови функции
7. ✅ **Документация** — Обнови CHANGELOG.md

## Quick Reference

| Команда | Описание |
|---------|----------|
| `git status` | Статус на промени |
| `git add .` | Добави всички промени |
| `git commit -m "msg"` | Commit с съобщение |
| `git push origin main` | Push към Gitea |
| `git pull origin main` | Pull от Gitea |
| `git log --oneline` | Кратък лог |
| `git diff` | Преглед на промени |
| `git stash` | Временно съхранение |

---

**Последно обновяване:** 3 ноември 2025  
**Repository:** https://git.vi-lab.eu/orion/zhar
