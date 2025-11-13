# ✅ Release Checklist

## 📋 Pre-Release Checklist

Преди да създадеш release, провери:

### 1. Code Quality
- [ ] Всички тестове минават
- [ ] Няма clippy warnings
- [ ] Кодът е форматиран (rustfmt)
- [ ] Няма breaking changes (или са документирани)

### 2. Version Management
- [ ] Версията е обновена в `pyproject.toml`
- [ ] Версиите са синхронизирани (`python3 scripts/sync_versions.py`)
- [ ] Версията следва SemVer формат
- [ ] Tag-ът не съществува вече

### 3. Documentation
- [ ] CHANGELOG е обновен
- [ ] README е актуализиран (ако има промени)
- [ ] Документацията е актуализирана

### 4. Testing
- [ ] Локални тестове минават
- [ ] CI тестове минават
- [ ] Wheels се build-ват успешно (локално тестване)

### 5. Git Status
- [ ] Всички промени са committed
- [ ] Branch-ът е синхронизиран с remote
- [ ] Няма uncommitted changes

---

## 🚀 Release Process

### Стъпка 1: Validation

```bash
# Проверка на версията
./scripts/validate_release.sh 2.2.17
```

### Стъпка 2: Create Release

```bash
# Автоматично създаване
./scripts/create_release.sh 2.2.17 "Bug fixes and improvements"
```

### Стъпка 3: Push

```bash
# Push промените и tag-а
git push origin main
git push origin v2.2.17
```

### Стъпка 4: Monitor

1. Провери GitHub Actions workflow
2. Изчакай build-овете да завършат
3. Провери GitHub Release
4. Провери PyPI (ако е конфигуриран)

---

## ✅ Post-Release Checklist

След създаване на release:

- [ ] GitHub Release е създаден
- [ ] Всички wheels са качени
- [ ] Release notes са правилни
- [ ] PyPI upload е успешен (ако е конфигуриран)
- [ ] Документацията е обновена с новата версия

---

## 🐛 Troubleshooting

### Validation Failed

```bash
# Проверка на версиите
python3 scripts/sync_versions.py

# Проверка на git status
git status

# Проверка на compilation
cd rust_core && cargo check
```

### Build Failed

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

### Tag Already Exists

```bash
# Проверка на съществуващи tags
git tag -l "v*"

# Изтриване на tag (ако е необходимо)
git tag -d v2.2.17
git push origin :refs/tags/v2.2.17
```

---

## 📚 Допълнителни ресурси

- [RELEASE_PROCESS.md](RELEASE_PROCESS.md) - Пълен release процес
- [Semantic Versioning](https://semver.org/)
- [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github)

---

**Дата:** 2025-01-27  
**Версия:** 1.0

