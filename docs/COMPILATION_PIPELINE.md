# ЖАР - Компилационен Pipeline

## 🎯 Преглед

ЖАР използва компилационен pipeline подобен на Python:

```
source.zhar → bytecode .zharc → изпълнение в интерпретатор
```

## 📋 Компоненти

### 1. Parser
Парсва source код и генерира AST (Abstract Syntax Tree).

### 2. Compiler
Генерира bytecode от AST.

### 3. Bytecode Writer
Записва bytecode във файл (`.zharc`).

### 4. Bytecode Loader
Зарежда bytecode от файл.

### 5. VM (Virtual Machine)
Изпълнява bytecode.

## 🔧 Използване

### От Rust

```rust
use zhar_core::compiler_pipeline::*;

// Компилиране на source файл
let pipeline = CompilationPipeline::new()
    .with_execution_mode("performance".to_string());
let bytecode_path = pipeline.compile_file(Path::new("program.zhar"))?;

// Зареждане на bytecode
let module = BytecodeLoader::load(&bytecode_path)?;

// Изпълнение в VM
let vm_bytecode = module.to_vm_bytecode();
// ... изпълнение в VM
```

### От Python

```python
import zhar_core

# Компилиране
pipeline = zhar_core.CompilationPipeline()
bytecode_path = pipeline.compile_file("program.zhar")

# Зареждане
module = zhar_core.BytecodeLoader.load(bytecode_path)

# Изпълнение
vm_bytecode = module.to_vm_bytecode()
```

## 📁 Bytecode Формат

### Структура на .zharc файл

```
[Magic: 4 bytes] "ZHAR"
[Version: 4 bytes] u32
[Module Name Length: 4 bytes] u32
[Module Name: N bytes] string
[Instructions Count: 4 bytes] u32
[Instructions: ...]
  - [Opcode: 1 byte] u8
  - [Has Operand: 1 byte] u8 (0 or 1)
  - [Operand: 8 bytes] u64 (if Has Operand == 1)
[Constants Length: 4 bytes] u32
[Constants: N bytes] bytes
[Metadata]
  - [Source File Length: 4 bytes] u32
  - [Source File: N bytes] string
  - [Compile Time: 8 bytes] u64 (Unix timestamp)
  - [Compiler Version Length: 4 bytes] u32
  - [Compiler Version: N bytes] string
  - [Execution Mode Length: 4 bytes] u32
  - [Execution Mode: N bytes] string
```

## 🎯 Компилационен Процес

### 1. Source → AST
```zhar
# source.zhar
печат("Здравей, свят!")
```

### 2. AST → Bytecode
```
LOAD_CONST 0
CALL 1
RETURN
```

### 3. Bytecode → .zharc файл
```
program.zharc (binary format)
```

### 4. .zharc → VM изпълнение
```
VM зарежда bytecode и го изпълнява
```

## 🔧 CLI Използване

### Компилиране
```bash
# Компилиране на source файл
zhar compile program.zhar

# Компилиране с режим на изпълнение
zhar compile program.zhar --mode performance

# Компилиране с output директория
zhar compile program.zhar --output-dir build/
```

### Изпълнение
```bash
# Изпълнение на source файл (компилира автоматично)
zhar run program.zhar

# Изпълнение на bytecode файл
zhar run program.zharc
```

## 📊 Преимущества

### 1. По-бързо зареждане
- Bytecode е по-бърз за зареждане от source код
- Няма нужда от повторно парсване

### 2. Оптимизации
- Bytecode може да бъде оптимизиран
- Може да се използват различни оптимизации според режима

### 3. Кеширане
- Bytecode файлове могат да се кешират
- Подобрява производителността при повторно изпълнение

## 🎯 Заключение

ЖАР компилационният pipeline предоставя:

1. **Ефективност** - bytecode е по-бърз за изпълнение
2. **Гъвкавост** - различни режими на компилация
3. **Оптимизации** - възможност за агресивни оптимизации
4. **Кеширане** - bytecode файлове могат да се кешират

**ЖАР е проектиран за ефективност и производителност!**

