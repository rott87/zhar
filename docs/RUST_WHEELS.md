# Rust Core Wheels - Build Guide

**Версия:** 2.2.3  
**Дата:** ноември 2025

Пълно ръководство за build на официални native wheels за Rust core на различни платформи.

---

## 📦 Поддържани платформи

### Linux
- **x86_64** (`x86_64-unknown-linux-gnu`) - Linux x64
- **aarch64** (`aarch64-unknown-linux-gnu`) - Linux arm64

### Windows
- **x86_64** (`x86_64-pc-windows-msvc`) - Windows x64

### macOS
- **x86_64** (`x86_64-apple-darwin`) - macOS Intel
- **aarch64** (`aarch64-apple-darwin`) - macOS Apple Silicon

---

## 🚀 Бърз старт

### Локално build (host платформа)

```bash
cd rust_core
make wheels
# или
maturin build --release --features python-bindings --out dist
```

### Build за конкретна платформа

```bash
# Linux x64
make wheel-linux-x64

# Linux arm64
make wheel-linux-arm64

# Windows x64
make wheel-windows

# macOS Intel
make wheel-macos-x64

# macOS Apple Silicon
make wheel-macos-arm64
```

---

## 🔧 Build профили

### Release (по подразбиране)
```bash
maturin build --release --features python-bindings --profile release
```

**Оптимизации:**
- `opt-level = 3` - Максимални оптимизации
- `lto = "thin"` - Thin LTO
- `codegen-units = 1` - Един codegen unit
- `panic = "abort"` - По-малък binary
- `strip = "symbols"` - Strip symbols

### Release LTO (Full LTO)
```bash
maturin build --release --features python-bindings --profile release-lto
```

**Оптимизации:**
- `lto = "fat"` - Full LTO за максимална оптимизация
- По-бавно компилиране, но по-добра производителност

### Release Size (Size-optimized)
```bash
maturin build --release --features python-bindings --profile release-size
```

**Оптимизации:**
- `opt-level = "z"` - Оптимизация за размер
- `target-cpu = "generic"` - Generic CPU
- По-малък binary размер

---

## 🏗️ CI/CD Build

### GitHub Actions

Wheels се build-ват автоматично при:
- Push на tag `v*`
- Manual workflow dispatch

**Workflow:** `.github/workflows/wheels.yml`

**Build матрица:**
- **OS:** Ubuntu, Windows, macOS
- **Arch:** x64, arm64 (където приложимо)
- **Python:** 3.10, 3.11, 3.12

### Локално CI build

```bash
# Симулиране на CI build
cd rust_core
maturin build --release \
  --features python-bindings \
  --target x86_64-unknown-linux-gnu \
  --profile release \
  --out dist
```

---

## 📝 Конфигурация

### pyproject.toml

```toml
[project]
name = "zhar-core"
version = "2.2.3"
requires-python = ">=3.10"

[tool.maturin]
features = ["python-bindings"]
release = true
strip = true
```

### Cargo.toml профили

```toml
[profile.release]
opt-level = 3
lto = "thin"
codegen-units = 1
panic = "abort"
strip = "symbols"
```

### .cargo/config.toml

```toml
[profile.release]
opt-level = 3
lto = "thin"
codegen-units = 1
panic = "abort"
strip = "symbols"
```

---

## 🔍 Проверка на wheels

### Локално тестване

```bash
# Build wheel
cd rust_core
make wheels

# Install wheel
make install-wheel

# Test wheel
make test-wheel
```

### Проверка на wheel

```bash
# Проверка на wheel metadata
pip show zhar-core

# Проверка на platform tag
python -c "import wheel; print(wheel.tags())"
```

---

## 📤 Публикуване на PyPI

### Автоматично (CI/CD)

Wheels се публикуват автоматично при push на tag:
```bash
git tag v2.2.3
git push origin v2.2.3
```

### Ръчно

```bash
# Build всички wheels
cd rust_core
make wheels

# Upload към PyPI
pip install twine
twine upload dist/**/*.whl dist/**/*.tar.gz
```

---

## 🐛 Troubleshooting

### Build грешки

**Проблем:** Cross-compilation не работи
**Решение:** Използвайте GitHub Actions за cross-compilation

**Проблем:** Maturin не намира Python
**Решение:** Уверете се, че Python 3.10+ е инсталиран

**Проблем:** Rust toolchain не е инсталиран
**Решение:** Инсталирайте с `rustup target add <target>`

### Platform-specific проблеми

**Linux:** Уверете се, че `patchelf` е инсталиран
```bash
sudo apt-get install patchelf  # Debian/Ubuntu
```

**macOS:** Уверете се, че Xcode Command Line Tools са инсталирани
```bash
xcode-select --install
```

**Windows:** Уверете се, че Visual Studio Build Tools са инсталирани

---

## 📚 Референции

- [Maturin Documentation](https://maturin.rs/)
- [PyO3 Documentation](https://pyo3.rs/)
- [Cargo Profiles](https://doc.rust-lang.org/cargo/reference/profiles.html)
- [Python Wheels](https://packaging.python.org/en/latest/guides/distributing-packages-using-setuptools/#wheels)

---

**🇧🇬 Rust Core Wheels - официални native wheels за ЖАР! 🇧🇬**

