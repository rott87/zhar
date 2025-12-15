# Repository Hygiene - Управление на размера

## Цел: < 500MB

Репозиторито трябва да остане леко и мащабируемо. Цел: под 500MB.

## Правила

### ❌ Не се комитват:

1. **Build артефакти**
   - `build/`, `build-*/`, `build_*/`
   - `**/target/` (Rust)
   - `**/_deps/` (CMake FetchContent)
   - `*.so`, `*.dll`, `*.dylib` (библиотеки)

2. **Големи файлове**
   - Datasets (>10MB)
   - Performance dumps
   - Build outputs
   - Binaries

3. **CI/CD артефакти**
   - Test results
   - Coverage reports (генерирани)
   - Log files

### ✅ Къде да се съхраняват:

- **Release assets** - GitHub/Gitea releases
- **Object storage** - S3, MinIO, etc.
- **Artifact registries** - CI/CD artifacts
- **Build pipeline** - Компилира се в CI

## CI Guard

Автоматична проверка на размера на репозиторито:

**Workflow:** `.github/workflows/repo-size-check.yml`

**Проверки:**
- ✅ Git directory size < 500MB
- ✅ Няма комитнати binaries (.so/.dll/.dylib)
- ✅ Няма големи файлове (>10MB)

**При fail:**
- CI workflow fail-ва
- Показва грешка с инструкции

## Почистване на репозиторито

### Автоматично почистване

```bash
# Премахва build артефакти от git (но запазва локално)
./scripts/clean_repo_size.sh

# Commit промяната
git commit -m "chore: Remove build artifacts from git"
```

### Ръчно почистване

```bash
# Премахни конкретни файлове
git rm --cached path/to/large/file

# Премахни директории
git rm -r --cached path/to/build/dir

# Commit
git commit -m "chore: Remove large files from git"
```

### Git GC (garbage collection)

След премахване на файлове, изпълни git gc:

```bash
# Почисти git history
git gc --prune=now --aggressive

# Провери размера
git count-objects -vH
```

## Native Backends - Стандартизация

Вижте [NATIVE_BACKENDS_ARTIFACTS.md](NATIVE_BACKENDS_ARTIFACTS.md) за пълни правила.

**Правило:** `.so`/`.dll`/`.dylib` не се комитват. Идват от:
- Build pipeline (maturin/cmake/go build)
- Release assets
- CI/CD artifacts

## Проверка на размера

### Локална проверка

```bash
# Git directory size
du -sh .git

# Git objects size
git count-objects -vH

# Големи файлове
find . -type f -size +10M -not -path './.git/*'
```

### CI проверка

Автоматично се изпълнява при:
- Pull requests
- Push към main/develop
- Ръчно изпълнение (workflow_dispatch)

## Best Practices

1. ✅ **Build в CI/CD** - Всички binaries се компилират в CI
2. ✅ **Release assets** - Binaries се публикуват като release assets
3. ✅ **.gitignore** - Всички build артефакти са игнорирани
4. ✅ **CI guard** - Автоматична проверка на размера
5. ❌ **НЕ комитвай** - Никога не комитвай build артефакти

## Миграция

Ако репозиторито вече е голямо:

1. **Идентифицирай проблемите:**
   ```bash
   git ls-files | xargs du -h | sort -rh | head -20
   ```

2. **Премахни build артефакти:**
   ```bash
   ./scripts/clean_repo_size.sh
   ```

3. **Git GC:**
   ```bash
   git gc --prune=now --aggressive
   ```

4. **Провери резултата:**
   ```bash
   git count-objects -vH
   ```

## Мониторинг

### Регулярни проверки

- При всеки PR - автоматично от CI
- При release - ръчна проверка
- Месечно - review на размера

### Алерти

Ако размерът надхвърли 500MB:
- CI fail-ва
- Показва грешка с инструкции
- Трябва да се почисти преди merge

