# ZIR (ЖАР Intermediate Representation) v3

## Преглед

ZIR е междинното представяне на ЖАР код, проектирано за:
- **Компактност**: Минимален размер с компактни опкодове
- **Ефективност**: Бързо изпълнение в VM
- **Interop**: Стабилен binary формат за Rust/Go/Python
- **Сериализация**: Може да се записва/чете от файл

## Структура

### Chunk - Вътрешно представяне

```cpp
class Chunk {
    std::vector<uint8_t> code;           // Компактни опкодове
    std::vector<double> numbers;         // Number constants pool
    std::vector<std::string> strings;    // String constants pool
    std::vector<bool> booleans;          // Boolean constants pool
    std::vector<std::string> names;      // Variable/function names
    std::vector<uint32_t> lines;         // Line info (debugging)
};
```

### Опкодове

Всички опкодове са `uint8_t` (1 byte):
- **Stack ops**: PUSH_NUMBER, PUSH_STRING, PUSH_BOOLEAN, PUSH_NULL
- **Variable ops**: LOAD_VAR, STORE_VAR, LOAD_CONST
- **Arithmetic**: ADD, SUB, MUL, DIV, MOD
- **Comparison**: EQ, NE, LT, LE, GT, GE
- **Logical**: AND, OR, NOT
- **Control flow**: JUMP, JUMP_IF_FALSE, JUMP_IF_TRUE, CALL, RETURN
- **Builtins**: PRINT
- **Special**: HALT

## Сериализация

### Binary Format (v3)

Стабилен формат за interop:
- **Magic**: `0x0052495A` ("ZIR\0")
- **Version**: 3
- **Little-endian** за всички multi-byte стойности
- **UTF-8** за strings

Виж [ZIR_FORMAT.md](ZIR_FORMAT.md) за пълна спецификация.

### C ABI API

```c
// Serialize
size_t zhar_v3_zir_serialize(ZharProgramHandle program, uint8_t* buffer, size_t buffer_size);
int zhar_v3_zir_serialize_to_file(ZharProgramHandle program, const char* filepath);

// Deserialize
ZharProgramHandle zhar_v3_zir_deserialize(const uint8_t* data, size_t data_size);
ZharProgramHandle zhar_v3_zir_deserialize_from_file(const char* filepath);

// Validate
int zhar_v3_zir_validate_format(const uint8_t* data, size_t data_size);
```

### C++ API

```cpp
auto program = zhar::compile("нека x = 10").value();

// Serialize
auto binary = program.serialize_binary();
program.serialize_to_file("program.zir");

// Deserialize
auto loaded = zhar::Program::deserialize_from_file("program.zir").value();

// Validate
bool valid = zhar::Program::validate_binary_format(binary);
```

## Пример

### Source Code
```zhar
нека x = 10
печат x
```

### ZIR Chunk
```
Code:
  0x12 0x00 0x00 0x00 0x00  // LOAD_CONST 0
  0x11 0x01 0x00 0x00 0x00  // STORE_VAR 1
  0x10 0x01 0x00 0x00 0x00  // LOAD_VAR 1
  0x60                       // PRINT
  0xFF                       // HALT

Tables:
  Numbers: [10.0]
  Names: ["x"]
```

## Interop

### Rust
```rust
let data = std::fs::read("program.zir")?;
let magic = u32::from_le_bytes([data[0], data[1], data[2], data[3]]);
assert_eq!(magic, 0x0052495A);
```

### Go
```go
data, _ := os.ReadFile("program.zir")
magic := binary.LittleEndian.Uint32(data[0:4])
if magic != 0x0052495A {
    log.Fatal("invalid ZIR format")
}
```

### Python
```python
import struct

with open("program.zir", "rb") as f:
    magic = struct.unpack("<I", f.read(4))[0]
    assert magic == 0x0052495A
```

## Стабилност

**ZIR v3 е фиксиран формат** и няма да се променя. За нови функции се използва нова версия.

---

**ZIR v3** - Стабилен binary формат за ЖАР! 🚀


