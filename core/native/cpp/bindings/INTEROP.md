# ЖАР C++ Core v2 - Интероп с други езици

## Преглед

ЖАР C++ Core v2 предоставя стабилен C ABI интерфейс за интероп с различни езици:
- **Rust**: bindgen/cbindgen → safe wrapper
- **Python**: CFFI (предпочитан) или pybind11
- **Go**: cgo към C ABI (предпочитан, стабилен)

## Архитектура

```
┌─────────────┐
│   ЖАР C++   │
│    Core     │
└──────┬──────┘
       │
       │ C ABI (extern "C")
       │
┌──────┴──────┐
│             │
├─ Rust ──────┤ bindgen → Safe wrapper
├─ Python ────┤ CFFI или pybind11
└─ Go ────────┘ cgo
```

## C ABI интерфейс

Всички езици използват същия C ABI интерфейс (`ffi/c_abi.h`):

```c
// Compiler
ZharCompilerHandle zhar_compiler_create(void);
void zhar_compiler_destroy(ZharCompilerHandle compiler);
ZharResultHandle zhar_compile(ZharCompilerHandle compiler, const char* source);

// Program
void zhar_program_destroy(ZharProgramHandle program);
int zhar_program_execute(ZharProgramHandle program);

// Serialization
size_t zhar_v3_zir_serialize(ZharProgramHandle program, uint8_t* buffer, size_t buffer_size);
ZharProgramHandle zhar_v3_zir_deserialize(const uint8_t* data, size_t data_size);
```

## Rust

### Метод: bindgen + Safe wrapper

**Предимства:**
- Автоматично генериране на bindings
- Type-safe wrappers
- RAII за resource management

**Виж:** [bindings/rust/README.md](rust/README.md)

## Python

### Метод 1: CFFI (предпочитан)

**Предимства:**
- Стабилен
- Лесен за използване
- Няма компилация

**Виж:** [bindings/python/README.md](python/README.md)

### Метод 2: pybind11 (само ако е нужно)

**Предимства:**
- Пълен достъп до C++ API
- std::expected support

**Недостатъци:**
- Изисква компилация
- По-сложен setup

## Go

### Метод: cgo (предпочитан)

**Предимства:**
- Стабилен
- Лесен за използване
- Интегриран в Go toolchain

**Виж:** [bindings/go/README.md](go/README.md)

## Сравнение

| Език | Метод | Стабилност | Лекота | Performance |
|------|-------|------------|--------|-------------|
| Rust | bindgen | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Python | CFFI | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Python | pybind11 | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Go | cgo | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

## Общи практики

1. **Използвайте C ABI** за максимална стабилност
2. **Resource management** - винаги освобождавайте ресурси
3. **Error handling** - конвертирайте C errors към native errors
4. **Тестове** - тествайте всички bindings
5. **Документация** - документирайте всички функции

## Пример: Една и съща програма на всички езици

### Source Code
```zhar
нека x = 10
печат x
```

### Rust
```rust
let program = zhar::compile("нека x = 10\nпечат x")?;
program.execute()?;
```

### Python (CFFI)
```python
program = zhar_core.compile("нека x = 10\nпечат x")
program.execute()
```

### Go
```go
program, err := zhar.Compile("нека x = 10\nпечат x")
if err != nil {
    log.Fatal(err)
}
defer program.Close()
program.Execute()
```

## Troubleshooting

### Library not found

**Linux:**
```bash
export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH
```

**macOS:**
```bash
export DYLD_LIBRARY_PATH=/usr/local/lib:$DYLD_LIBRARY_PATH
```

### Include path

```bash
export CGO_CFLAGS="-I/usr/local/include"
export CGO_LDFLAGS="-L/usr/local/lib -lzhar_cpp_core"
```

---

**Интероп** - Един C ABI, много езици! 🌍


