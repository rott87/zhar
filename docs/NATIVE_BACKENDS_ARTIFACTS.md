# Native Backends - Стандартизация на артефактите

## Правило: Binaries не се комитват

**Стандарт:** `.so`/`.dll`/`.dylib` файлове **НЕ се комитват** в git.

Те идват от:
- **Build pipeline** (maturin/cmake/go build)
- **Release assets** (GitHub/Gitea releases)
- **Artifact registries** (CI/CD artifacts)

## Build Pipeline

### Rust Backend (maturin)

```bash
# Development build
cd rust_core
maturin develop --release

# Production build
maturin build --release
# Output: target/wheels/zhar_core-*.whl
```

**Артефакти:**
- `rust_core/target/` - не се комитва
- `*.so` файлове - не се комитват

### C++ Backend (CMake)

```bash
# Build
cd core/native/cpp
mkdir build && cd build
cmake ..
make

# Output: build/libzhar_cpp_core.so
```

**Артефакти:**
- `core/native/cpp/build*/` - не се комитва
- `core/native/cpp/build*/_deps/` - не се комитва (CMake FetchContent)
- `*.so` файлове - не се комитват

### Go Backend (go build)

```bash
# Build
cd core/native/go
go build -buildmode=c-shared -o libzhar_go_kernels.so kernels.go

# Output: libzhar_go_kernels.so
```

**Артефакти:**
- `core/native/go/libzhar_go_kernels.so` - не се комитва
- `core/native/go/build/` - не се комитва

## .gitignore правила

Всички build артефакти са в `.gitignore`:

```gitignore
# Compiled binaries
*.so
*.so.*
*.dll
*.dylib

# Build directories
build/
build-*/
build_*/
**/_deps/
**/target/
```

## CI/CD Integration

### Build и Release

1. **CI Build** - Компилира binaries в CI/CD pipeline
2. **Artifacts** - Запазва binaries като CI artifacts
3. **Release** - Прилага binaries като release assets

### Пример workflow:

```yaml
- name: Build C++ Core
  run: |
    cd core/native/cpp
    mkdir build && cd build
    cmake .. && make
    
- name: Upload artifacts
  uses: actions/upload-artifact@v3
  with:
    name: cpp-core-binaries
    path: core/native/cpp/build/libzhar_cpp_core.so
```

## Проверка

### Локална проверка

```bash
# Проверка за комитнати binaries
git ls-files | grep -E '\.(so|dll|dylib)$'

# Трябва да върне празен резултат
```

### CI проверка

CI workflow автоматично проверява за комитнати binaries и fail-ва ако намери такива.

## Миграция

Ако има вече комитнати binaries:

```bash
# Премахни от git (но запази локално)
git rm --cached core/native/cpp/build*/lib*.so
git rm --cached core/native/go/lib*.so

# Commit промяната
git commit -m "chore: Remove binaries from git (build artifacts)"
```

## Best Practices

1. ✅ **Build в CI/CD** - Всички binaries се компилират в CI
2. ✅ **Release assets** - Binaries се публикуват като release assets
3. ✅ **.gitignore** - Всички build артефакти са игнорирани
4. ❌ **НЕ комитвай** - Никога не комитвай `.so`/`.dll`/`.dylib` файлове

