# ZIR v3 Binary Format Specification

## Общ преглед

ZIR (ЖАР Intermediate Representation) v3 е стабилен binary формат за сериализация на компилиран ЖАР код. Форматът е проектиран за:
- **Компактност**: Минимален размер
- **Бързо четене**: Оптимизиран за последователен достъп
- **Interop**: Може да се чете от Rust/Go/Python/C++
- **Стабилност**: Версия 3 е фиксирана и няма да се променя

## Binary Format

### Header (16 bytes)

```
Offset  Size    Type      Description
------  ----    ----      -----------
0-3     4       uint32_t  Magic: 0x0052495A ("ZIR\0" little-endian)
4-5     2       uint16_t  Version: 3
6-7     2       uint16_t  Flags: Reserved (0)
8-11    4       uint32_t  Code size (bytes)
12-15   4       uint32_t  Total file size (bytes)
```

### Code Section

След header-а следва code секцията:

```
Offset  Size    Type      Description
------  ----    ----      -----------
16+     N       uint8_t[] Code bytes (N = code_size)
```

### Tables Section

След code секцията следват таблиците:

#### Numbers Table

```
Offset  Size    Type      Description
------  ----    ----      -----------
0-3     4       uint32_t  Count of numbers
4+      8*N     double[]  Numbers (little-endian, 8 bytes each)
```

#### Strings Table

```
Offset  Size    Type      Description
------  ----    ----      -----------
0-3     4       uint32_t  Count of strings
4+      ...     ...       Strings (variable length)
```

Всеки string:
```
Offset  Size    Type      Description
------  ----    ----      -----------
0-3     4       uint32_t  Length in bytes (UTF-8)
4+      N       uint8_t[] UTF-8 encoded string
```

#### Booleans Table

```
Offset  Size    Type      Description
------  ----    ----      -----------
0-3     4       uint32_t  Count of booleans
4+      N       uint8_t[] Booleans (1 byte each: 0=false, 1=true)
```

#### Names Table

```
Offset  Size    Type      Description
------  ----    ----      -----------
0-3     4       uint32_t  Count of names
4+      ...     ...       Names (variable length, same format as strings)
```

## Опкодове (Opcode)

Всички опкодове са `uint8_t` (1 byte):

| Opcode | Hex | Name | Operand |
|--------|-----|------|---------|
| 0x01   | PUSH_NUMBER | Index in numbers table (uint32_t) |
| 0x02   | PUSH_STRING | Index in strings table (uint32_t) |
| 0x03   | PUSH_BOOLEAN | Index in booleans table (uint32_t) |
| 0x04   | PUSH_NULL | None |
| 0x10   | LOAD_VAR | Index in names table (uint32_t) |
| 0x11   | STORE_VAR | Index in names table (uint32_t) |
| 0x12   | LOAD_CONST | Index in constants table (uint32_t) |
| 0x20   | ADD | None |
| 0x21   | SUB | None |
| 0x22   | MUL | None |
| 0x23   | DIV | None |
| 0x24   | MOD | None |
| 0x30   | EQ | None |
| 0x31   | NE | None |
| 0x32   | LT | None |
| 0x33   | LE | None |
| 0x34   | GT | None |
| 0x35   | GE | None |
| 0x40   | AND | None |
| 0x41   | OR | None |
| 0x42   | NOT | None |
| 0x50   | JUMP | Offset (uint32_t, relative) |
| 0x51   | JUMP_IF_FALSE | Offset (uint32_t, relative) |
| 0x52   | JUMP_IF_TRUE | Offset (uint32_t, relative) |
| 0x53   | CALL | Argument count (uint8_t) |
| 0x54   | RETURN | None |
| 0x60   | PRINT | None |
| 0xFF   | HALT | None |

## Endianness

Всички multi-byte стойности са **little-endian**:
- `uint16_t`: 2 bytes, LSB first
- `uint32_t`: 4 bytes, LSB first
- `double`: 8 bytes, IEEE 754, LSB first

## String Encoding

Всички strings са **UTF-8** encoded.

## Пример

### Source Code
```zhar
нека x = 10
печат x
```

### ZIR Representation

**Code:**
```
0x12 0x00 0x00 0x00 0x00  // LOAD_CONST 0 (number 10.0)
0x11 0x01 0x00 0x00 0x00  // STORE_VAR 1 (name "x")
0x10 0x01 0x00 0x00 0x00  // LOAD_VAR 1 (name "x")
0x60                       // PRINT
0xFF                       // HALT
```

**Tables:**
- Numbers: [10.0]
- Strings: []
- Booleans: []
- Names: ["x"]

### Binary File Structure

```
[Header: 16 bytes]
  Magic: 0x0052495A
  Version: 3
  Flags: 0
  Code size: 21
  Total size: <calculated>

[Code: 21 bytes]
  0x12 0x00 0x00 0x00 0x00
  0x11 0x01 0x00 0x00 0x00
  0x10 0x01 0x00 0x00 0x00
  0x60
  0xFF

[Numbers table]
  Count: 1
  [10.0 as double]

[Strings table]
  Count: 0

[Booleans table]
  Count: 0

[Names table]
  Count: 1
  Length: 1
  "x"
```

## C ABI API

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

## Rust/Go Interop

Форматът е проектиран да се чете лесно от Rust и Go:

### Rust Example
```rust
let magic = u32::from_le_bytes([data[0], data[1], data[2], data[3]]);
assert_eq!(magic, 0x0052495A);
let version = u16::from_le_bytes([data[4], data[5]]);
assert_eq!(version, 3);
```

### Go Example
```go
magic := binary.LittleEndian.Uint32(data[0:4])
if magic != 0x0052495A {
    return fmt.Errorf("invalid magic")
}
version := binary.LittleEndian.Uint16(data[4:6])
if version != 3 {
    return fmt.Errorf("unsupported version: %d", version)
}
```

## Версии

- **v1**: Първоначален формат (deprecated)
- **v2**: Подобрен формат (deprecated)
- **v3**: Текущ стабилен формат (фиксиран)

## Стабилност

Версия 3 е **фиксирана** и няма да се променя. За нови функции се използва нова версия (v4, v5, etc.).

---

**ZIR v3** - Стабилен binary формат за ЖАР! 🚀


