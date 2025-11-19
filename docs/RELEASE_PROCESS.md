# 🚀 Release Process - ЖАР

## 📋 Преглед

ЖАР използва автоматизиран release процес с:
- ✅ **SemVer** версиониране
- ✅ **Автоматична синхронизация** на версии между файлове
- ✅ **Multi-platform wheels** (Linux/macOS/Windows)
- ✅ **GitHub Releases** с автоматично качване на assets
- ✅ **PyPI upload** (опционално)

## 🕒 Release Cycle (alpha → beta → rc → stable)

| Phase | Tag pattern | Branch source | Цел | Гейтинг критерии |
|-------|-------------|---------------|-----|------------------|
| Alpha | `vX.Y.Z-alpha.N` | `main` (PGO/LTO nightly build) | feature-complete snapshot за ранно тестване от VI Lab | ✅ CI зелено, ✅ unit + smoke тестове, ✅ Docker playground build |
| Beta  | `vX.Y.Z-beta.N`  | `release/X.Y` branch | feature freeze, документация, dry-run на всички артефакти | ✅ Alpha checklist, ✅ docs & examples обновени, ✅ wheels + docker images качени в pre-release |
| RC    | `vX.Y.Z-rc.N`    | `release/X.Y` branch | кандидат за stable; само bug/perf fixes | ✅ `docs/RELEASE_CHECKLIST.md`, ✅ regression & performance бенчове, ✅ подписи/SHASUM публикувани |
| Stable| `vX.Y.Z`         | tag върху `release/X.Y` (merge → `main`) | официално издание за публичен канал | ✅ RC приет, ✅ всички assets качени в GitHub Release, ✅ PyPI/cargo/docker push завършени |

### Tagging & GitHub Releases

- Всеки tag (alpha/beta/rc/stable) стартира `release.yml` и създава **GitHub Release** със съответния pre-release flag.
- Release notes се генерират автоматично; при RC и stable се преглеждат ръчно преди публикуване.
- Теглата се именуват `v2.3.0-alpha.1`, `v2.3.0-beta.1`, `v2.3.0-rc.1`, `v2.3.0`. Stable винаги е последен и без префикс.

### Branch Policy

1. `main` приема feature work и nightly алфи чрез `scripts/create_release.sh --channel alpha`.
2. При подготовка на версия `X.Y`, създай `release/X.Y` и прехвърли всички блокиращи фиксове там.
3. Beta и RC таговете винаги идват от `release/X.Y`. След stable, branch-ът се мерджва и маркира като protected.

### Checklist per Phase

- **Alpha:** минимален smoke тест, `docker-compose build playground`, `maturin build --release --features python-bindings`.
- **Beta:** изпълни целия `docs/RELEASE_CHECKLIST.md`, добави changelog секция, качи предварителните docker/wheel артефакти в Release (mark as pre-release).
- **RC:** подписани SHASUM файлове (`scripts/create_release.sh --generate-shasums`), final docs (`cargo doc --no-deps --workspace`), `docker push` към `ghcr.io`.
- **Stable:** повторна валидация (`scripts/validate_release.sh vX.Y.Z`), PyPI/cargo публикация, финален Release с всички assets и checksums.

---

## 🔄 Version Synchronization

### Автоматична синхронизация

Версиите се синхронизират автоматично между:
- `pyproject.toml` (main project)
- `rust_core/Cargo.toml` (Rust crate)
- `rust_core/pyproject.toml` (Python package)

**Source of truth:** `pyproject.toml`

### Ръчна синхронизация

```bash
# Синхронизирай версии
python3 scripts/sync_versions.py
```

---

## 📦 Създаване на Release

### Метод 1: Автоматичен (Препоръчителен)

```bash
# Използвай helper скрипта
./scripts/create_release.sh [version] [message]

# Пример:
./scripts/create_release.sh 2.2.17 "Bug fixes and improvements"
```

**Какво прави скриптът:**
1. ✅ Валидира версията (SemVer)
2. ✅ Синхронизира версиите във всички файлове
3. ✅ Създава commit с версията
4. ✅ Създава git tag
5. ✅ Показва инструкции за push

**След това:**
```bash
# Push промените и tag-а
git push origin main
git push origin v2.2.17
```

### Метод 2: Ръчен

```bash
# 1. Обнови версията в pyproject.toml
# 2. Синхронизирай версиите
python3 scripts/sync_versions.py

# 3. Commit промените
git add pyproject.toml rust_core/Cargo.toml rust_core/pyproject.toml
git commit -m "chore: bump version to 2.2.17"

# 4. Създай tag
git tag -a v2.2.17 -m "Release 2.2.17"

# 5. Push
git push origin main
git push origin v2.2.17
```

---

## 🏗️ Build Process

### Автоматичен Build (GitHub Actions)

При push на tag `v*.*.*`, workflow-ът автоматично:

1. **🔄 Sync Versions** - Синхронизира версиите
2. **🏗️ Build Wheels** - Build-ва wheels за:
   - Linux x64 (Python 3.10, 3.11, 3.12)
   - Linux arm64 (Python 3.10, 3.11, 3.12)
   - Windows x64 (Python 3.10, 3.11, 3.12)
   - macOS x64 (Python 3.10, 3.11)
   - macOS arm64 (Python 3.10, 3.11, 3.12)
3. **📦 Build sdist** - Source distribution
4. **🏷️ Create Release** - GitHub Release с changelog
5. **📤 Upload Assets** - Качва wheels и sdist към release
6. **📤 Upload to PyPI** - (ако `PYPI_API_TOKEN` е зададен)

### Локален Build

```bash
cd rust_core

# Build за текущата платформа
maturin build --release --features python-bindings

# Build за конкретна платформа
maturin build --release \
  --features python-bindings \
  --target x86_64-unknown-linux-gnu

# Build source distribution
maturin sdist
```

## 📦 Release Artifacts Matrix (VI Lab)

| Категория | Какво доставяме | Tooling / източник | Какво качваме в Release |
|-----------|-----------------|--------------------|-------------------------|
| Python wheels | manylinux + Windows + macOS wheels + `sdist` | `scripts/create_release.sh` → `release.yml` (`maturin build --release --features python-bindings`) | Всички `.whl` + `*.tar.gz`, `SHA256SUMS.txt` |
| Rust crates & docs | `zhar_core` crate + generated docs | `cargo publish -p zhar_core`, `cargo doc --no-deps --workspace --all-features` | `cargo publish` output (as note) + `zhar-core-docs-${TAG}.tar.gz` |
| Docker images | Playground, Dev API, Runner | `playground_v3/Dockerfile`, `web/Dockerfile`, `docker-compose.yml` | Release note section с image tags + digest файл (`docker-digests-${TAG}.txt`) |

### Python Wheels (maturin)

- Препоръчително: `./scripts/create_release.sh v2.3.0-alpha.1 "Alpha 1"` – скриптът подготвя changelog, синхронизира версиите и стартира `release.yml`.
- Резервен локален build:

```bash
cd rust_core
export MATURIN_PGO=1  # активира PGO/LTO флаговете от pyproject.toml
maturin build --release --features "python-bindings jit simd" --out dist/
maturin sdist
sha256sum dist/* > SHA256SUMS.txt
```

- В GitHub Release (alpha/beta/rc/stable) прикачваме всички `dist/*.whl`, `dist/*.tar.gz` и `SHA256SUMS.txt`. PyPI upload се задейства автоматично за stable ако `PYPI_API_TOKEN` е наличен.

### Rust crate и документация

```bash
cd rust_core
cargo publish -p zhar_core --allow-dirty
cargo doc --no-deps --workspace --all-features
tar -C target/doc -czf ../artifacts/zhar-core-docs-${TAG}.tar.gz .
```

- Публикуваме crate-a след успешен RC. Документацията се качва като артефакт във Release и се синхронизира с `docs.zhar.bg`.
- Release notes включва `cargo publish` URL и commit hash за проследимост.

### Docker images (playground, dev, runner)

```bash
export REGISTRY=ghcr.io/vi-team-security-group
export TAG=v2.3.0-beta.1

# Playground (Flask playground API)
docker build -f playground_v3/Dockerfile -t ${REGISTRY}/zhar-playground:${TAG} .
docker push ${REGISTRY}/zhar-playground:${TAG}

# Dev image (web interpreter + tooling)
docker build -f web/Dockerfile -t ${REGISTRY}/zhar-dev:${TAG} web
docker push ${REGISTRY}/zhar-dev:${TAG}

# Runner image (CLI runner) – reuse dev bits, different entrypoint at runtime
docker tag ${REGISTRY}/zhar-dev:${TAG} ${REGISTRY}/zhar-runner:${TAG}
docker push ${REGISTRY}/zhar-runner:${TAG}
```

- Compose smoke тест:
  ```bash
  TAG=v2.3.0-beta.1 docker compose build playground
  TAG=v2.3.0-beta.1 docker compose up playground -d
  ```
- В Release-а добавяме файл `docker-digests-${TAG}.txt` с `docker inspect --format '{{index .RepoDigests 0}}'`.
- Digests се копират и в internal VI Lab registry (`registry.zhar.bg`) чрез `docker pull` + `docker tag` + `docker push`.

---

## 📊 Supported Platforms

### Linux
- **x86_64-unknown-linux-gnu** (x64)
- **aarch64-unknown-linux-gnu** (arm64)

### Windows
- **x86_64-pc-windows-msvc** (x64)

### macOS
- **x86_64-apple-darwin** (Intel, deprecated)
- **aarch64-apple-darwin** (Apple Silicon)

### Python Versions
- Python 3.10
- Python 3.11
- Python 3.12

---

## 🔐 Secrets Configuration

### GitHub Secrets

За автоматично качване в PyPI, добави secret:

**Name:** `PYPI_API_TOKEN`  
**Value:** PyPI API token (от https://pypi.org/manage/account/token/)

### Как да добавиш secret:

1. Отиди в: `Settings` → `Secrets and variables` → `Actions`
2. Кликни `New repository secret`
3. Име: `PYPI_API_TOKEN`
4. Стойност: Твоят PyPI API token
5. Save

---

## 📝 Release Notes

### Автоматично генериране

Release notes се генерират автоматично от:
- Git commits между последния tag и текущия
- Format: `- Commit message (hash)`

### Ръчно редактиране

След създаване на release, можеш да редактираш notes в GitHub:
1. Отиди в `Releases`
2. Кликни на release-а
3. Кликни `Edit`
4. Редактирай release notes
5. Save

---

## ✅ Verification

### Проверка на версиите

```bash
# Проверка на синхронизация
python3 scripts/sync_versions.py

# Ръчна проверка
grep '^version = ' pyproject.toml
grep '^version = ' rust_core/Cargo.toml
grep '^version = ' rust_core/pyproject.toml
```

### Проверка на wheels

```bash
# Инсталирай wheel локално
pip install rust_core/dist/*.whl

# Тествай
python -c "import zhar_core; print(zhar_core.__version__)"
```

---

## 🐛 Troubleshooting

### Версиите не се синхронизират

```bash
# Проверка на скрипта
python3 scripts/sync_versions.py

# Ръчна синхронизация
# 1. Обнови pyproject.toml
# 2. Изпълни sync script
```

### Build грешки

```bash
# Проверка на Rust toolchain
rustc --version
cargo --version

# Проверка на maturin
maturin --version

# Локален build за тестване
cd rust_core
maturin build --release --features python-bindings
```

### PyPI upload не работи

1. Провери дали `PYPI_API_TOKEN` secret е зададен
2. Провери дали token-ът е валиден
3. Провери дали версията не съществува вече в PyPI

---

## 📚 Допълнителни ресурси

- [Semantic Versioning](https://semver.org/)
- [Maturin Documentation](https://maturin.rs/)
- [GitHub Actions](https://docs.github.com/en/actions)
- [PyPI Publishing](https://packaging.python.org/en/latest/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/)

---

## 🎯 Best Practices

1. ✅ **Винаги използвай SemVer** - MAJOR.MINOR.PATCH
2. ✅ **Синхронизирай версиите преди release**
3. ✅ **Тествай локално преди push на tag**
4. ✅ **Проверявай GitHub Actions workflow след push**
5. ✅ **Добавяй подробни release notes**

---

**Дата:** 2025-01-27  
**Версия:** 1.0

