# 🚀 Release Policy - ЖАР

## 📋 Преглед

ЖАР следва **Semantic Versioning (SemVer)** формат: `MAJOR.MINOR.PATCH[-PRERELEASE]`

- **MAJOR** (X.0.0): Breaking changes, промени в ABI/FFI, премахване на features
- **MINOR** (x.Y.0): Нови features, backwards-compatible промени
- **PATCH** (x.y.Z): Bug fixes, security patches, backwards-compatible подобрения
- **PRERELEASE** (x.y.z-alpha.N, x.y.z-beta.N, x.y.z-rc.N): Pre-release версии

---

## 🔄 Release Cycle

ЖАР използва формален release цикъл: **alpha → beta → rc → stable**

| Phase | Tag Pattern | Branch | Цел | Гейтинг |
|-------|-------------|--------|-----|---------|
| **Alpha** | `vX.Y.Z-alpha.N` | `main` | Feature-complete snapshot за ранно тестване | ✅ CI зелено, ✅ smoke тестове, ✅ Docker build |
| **Beta** | `vX.Y.Z-beta.N` | `release/X.Y` | Feature freeze, документация, dry-run артефакти | ✅ Alpha checklist, ✅ docs обновени, ✅ pre-release assets |
| **RC** | `vX.Y.Z-rc.N` | `release/X.Y` | Кандидат за stable; само bug/perf fixes | ✅ Release checklist, ✅ regression бенчове, ✅ подписи/SHASUM |
| **Stable** | `vX.Y.Z` | `release/X.Y` → `main` | Официално издание за публичен канал | ✅ RC приет, ✅ всички assets, ✅ PyPI/cargo/docker push |

---

## 📈 Критерии за версиониране

### MAJOR версия (X.0.0)

Повишава се когато:

- ✅ **Breaking changes** в езика (синтаксис, семантика)
- ✅ **ABI/FFI breaking changes** (промени в C/Rust/Python API)
- ✅ **Премахване на features** или deprecated функции
- ✅ **Промени в ZPM manifest** формат (несовместими)
- ✅ **Промени в bytecode формат** (несовместими)

**Примери:**
- Промяна в синтаксиса на функции: `2.2.x` → `3.0.0`
- Премахване на deprecated builtin: `2.2.x` → `3.0.0`
- Промяна в FFI структури: `2.2.x` → `3.0.0`

### MINOR версия (x.Y.0)

Повишава се когато:

- ✅ **Нови features** (backwards-compatible)
- ✅ **Нови builtin функции**
- ✅ **Нови стандартни библиотеки** или модули
- ✅ **Подобрения в производителността** (без промяна в API)
- ✅ **Нови ZPM команди** или опции (backwards-compatible)
- ✅ **Разширяване на LSP** функционалност

**Примери:**
- Добавяне на нов оператор: `2.2.x` → `2.3.0`
- Нова stdlib функция: `2.2.x` → `2.3.0`
- Подобрение на JIT компилатор: `2.2.x` → `2.3.0`

### PATCH версия (x.y.Z)

Повишава се когато:

- ✅ **Bug fixes** (без промяна в API)
- ✅ **Security patches**
- ✅ **Документационни подобрения**
- ✅ **CI/CD подобрения**
- ✅ **Тестови подобрения**
- ✅ **Малки оптимизации** (без промяна в поведението)

**Примери:**
- Fix на parser bug: `2.2.20` → `2.2.21`
- Security fix: `2.2.20` → `2.2.21`
- Документационна корекция: `2.2.20` → `2.2.21`

---

## 🎯 Pre-release версии

### Alpha (vX.Y.Z-alpha.N)

- **Кога:** Feature-complete snapshot, но нестабилен
- **Цел:** Ранно тестване от VI Lab, интеграционни тестове
- **Критерии:**
  - ✅ CI минава (unit + smoke тестове)
  - ✅ Docker playground build работи
  - ✅ Wheels се build-ват успешно (локално)

**Пример:** `v3.0.0-alpha.1`, `v3.0.0-alpha.2`

### Beta (vX.Y.Z-beta.N)

- **Кога:** Feature freeze, документация готова
- **Цел:** Публично тестване, feedback от потребители
- **Критерии:**
  - ✅ Alpha checklist изпълнен
  - ✅ Документация обновена
  - ✅ Wheels + Docker images качени в pre-release
  - ✅ Release notes генерирани

**Пример:** `v3.0.0-beta.1`, `v3.0.0-beta.2`

### RC (Release Candidate) (vX.Y.Z-rc.N)

- **Кога:** Кандидат за stable, само bug/perf fixes
- **Цел:** Финална валидация преди stable
- **Критерии:**
  - ✅ `docs/RELEASE_CHECKLIST.md` изпълнен
  - ✅ Regression & performance бенчове минават
  - ✅ Подписи/SHASUM публикувани
  - ✅ Final docs (`cargo doc --no-deps --workspace`)

**Пример:** `v3.0.0-rc.1`, `v3.0.0-rc.2`

### Stable (vX.Y.Z)

- **Кога:** RC приет, всички gates минават
- **Цел:** Официално издание за публичен канал
- **Критерии:**
  - ✅ RC приет (няма критични bugs)
  - ✅ Всички assets качени в GitHub Release
  - ✅ PyPI/cargo/docker push завършени
  - ✅ Release notes прегледани и одобрени

**Пример:** `v3.0.0`

---

## 📦 Release Artifacts

Всеки release (alpha/beta/rc/stable) трябва да включва:

### Python Wheels
- ✅ **manylinux** (x86_64, aarch64) за Python 3.10, 3.11, 3.12
- ✅ **macOS** (x86_64, arm64) за Python 3.10, 3.11, 3.12
- ✅ **Windows** (x64) за Python 3.10, 3.11, 3.12
- ✅ **Source distribution** (sdist) - `.tar.gz`

### Rust Artifacts
- ✅ **Crate** (`zhar_core`) публикуван в crates.io (само stable)
- ✅ **Documentation** (`cargo doc --no-deps --workspace --all-features`) качен като `.tar.gz`

### Docker Images
- ✅ **Playground** (`ghcr.io/vi-team-security-group/zhar-playground:vX.Y.Z`)
- ✅ **Dev API** (`ghcr.io/vi-team-security-group/zhar-dev-api:vX.Y.Z`)
- ✅ **Runner** (`ghcr.io/vi-team-security-group/zhar-runner:vX.Y.Z`)

### Checksums & Signatures
- ✅ **SHA256SUMS.txt** за всички wheels и sdist
- ✅ **GPG signatures** (опционално, за stable)

---

## 🔧 Процес на създаване

### 1. Alpha Release

```bash
# От main branch
./scripts/create_release.sh 3.0.0-alpha.1 "First alpha release"
git push origin main
git push origin v3.0.0-alpha.1
```

### 2. Beta Release

```bash
# Създай release branch
git checkout -b release/3.0
git push origin release/3.0

# От release branch
./scripts/create_release.sh 3.0.0-beta.1 "First beta release"
git push origin release/3.0
git push origin v3.0.0-beta.1
```

### 3. RC Release

```bash
# От release branch (след bug fixes)
./scripts/create_release.sh 3.0.0-rc.1 "Release candidate 1"
git push origin release/3.0
git push origin v3.0.0-rc.1
```

### 4. Stable Release

```bash
# От release branch (след RC одобрение)
./scripts/create_release.sh 3.0.0 "Stable release 3.0.0"
git push origin release/3.0
git push origin v3.0.0

# Merge в main
git checkout main
git merge release/3.0
git push origin main
```

---

## ✅ Release Checklist

Виж `docs/RELEASE_CHECKLIST.md` за пълен checklist.

**Бърз преглед:**
- [ ] Всички тестове минават
- [ ] Версиите са синхронизирани
- [ ] Документацията е обновена
- [ ] CI минава
- [ ] Release notes са генерирани
- [ ] Артефактите са качени

---

## 📚 Допълнителни ресурси

- [RELEASE_PROCESS.md](docs/RELEASE_PROCESS.md) - Пълен release процес
- [RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md) - Детайлен checklist
- [Semantic Versioning](https://semver.org/) - Официална спецификация
- [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github) - GitHub документация

---

**Дата:** 2025-01-27  
**Версия:** 1.0  
**Поддържа се от:** ЖАР Core Team

