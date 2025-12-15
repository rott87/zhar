# Следващи стъпки - Почистване на репозиторито

## Текущо състояние

- **Размер на .git:** 2.4GB (цел: < 500MB)
- **Build артефакти в git:** 339 файла
- **Статус:** Трябва почистване

## Стъпка 1: Премахване на build артефакти от git

### Автоматично (препоръчително)

```bash
# Изпълни скрипта за почистване
./scripts/clean_repo_size.sh

# Провери промените
git status

# Commit промяната
git commit -m "chore: Remove build artifacts from git"
```

### Ръчно (ако е необходимо)

```bash
# Премахни CMake dependencies
git rm -r --cached core/native/cpp/build*/_deps/
git rm -r --cached core/native/cpp/build_test/_deps/

# Премахни Rust target
git rm -r --cached core/native/cpp/bindings/rust/target/

# Премахни binaries
git rm --cached core/native/cpp/build*/lib*.so*
git rm --cached core/native/go/lib*.so

# Commit
git commit -m "chore: Remove build artifacts from git"
```

## Стъпка 2: Git Garbage Collection

След премахване на файлове, изпълни git gc за да почистиш history:

```bash
# Почисти git history
git gc --prune=now --aggressive

# Провери новия размер
git count-objects -vH
du -sh .git
```

**Очакван резултат:** Размерът трябва да падне значително (от 2.4GB до под 500MB).

## Стъпка 3: Push промените

```bash
# Push към remote
git push vi-lab main

# Ако има проблеми с размера, може да се наложи force push
# (само ако сте сигурни че никой друг не работи върху същия branch)
```

## Стъпка 4: Проверка на CI Guard

След push, CI guard автоматично ще провери:

- ✅ Git size < 500MB
- ✅ Няма комитнати binaries
- ✅ Няма големи файлове

Ако CI fail-не, провери грешките и поправи.

## Стъпка 5: Мониторинг

### Регулярни проверки

```bash
# Проверка на размера
git count-objects -vH

# Проверка за комитнати binaries
git ls-files | grep -E '\.(so|dll|dylib)$'

# Проверка за големи файлове
find . -type f -size +10M -not -path './.git/*'
```

### Алерти

Ако размерът надхвърли 500MB:
- CI guard ще fail-не
- Провери какво е причинило увеличението
- Почисти преди merge

## Важни бележки

### ⚠️ Внимание

1. **Файловете остават на диска** - `git rm --cached` премахва само от git, не от файловата система
2. **History се запазва** - Старите версии на файловете остават в git history
3. **Git GC е важно** - Без `git gc`, размерът няма да намалее значително

### ✅ Best Practices

1. **Build в CI/CD** - Всички binaries се компилират в CI
2. **Release assets** - Binaries се публикуват като release assets
3. **.gitignore** - Всички build артефакти са игнорирани
4. **CI guard** - Автоматична проверка на размера

## Troubleshooting

### Проблем: Git size не намалява след git gc

**Решение:**
```bash
# По-агресивно почистване
git reflog expire --expire=now --all
git gc --prune=now --aggressive

# Провери размера
git count-objects -vH
```

### Проблем: CI guard fail-ва

**Решение:**
1. Провери грешките в CI логовете
2. Премахни проблемните файлове
3. Commit и push отново

### Проблем: Файловете се връщат след pull

**Решение:**
- Уверете се че `.gitignore` е правилно конфигуриран
- Проверете че файловете не са в git history

## Допълнителни ресурси

- [REPO_HYGIENE.md](REPO_HYGIENE.md) - Пълно ръководство
- [NATIVE_BACKENDS_ARTIFACTS.md](NATIVE_BACKENDS_ARTIFACTS.md) - Правила за backends
- `.github/workflows/repo-size-check.yml` - CI guard workflow

