# IDE интеграции с v3

## Преглед

v3 предоставя по-ясен API който улеснява IDE интеграциите значително.

## 🎯 Language Server Protocol (LSP)

### Структурирани грешки за LSP

```cpp
// v3 Error структура е идеална за LSP
struct Error {
    ErrorCode code;
    Span range;  // LSP използва Range
    std::string message;
    std::vector<Note> notes;  // Related locations
};

// LSP Diagnostic
Diagnostic {
    range: Error.range.to_lsp_range(),
    severity: Error.code.to_lsp_severity(),
    message: Error.message,
    relatedInformation: Error.notes.to_lsp_related()
}
```

### Примерна LSP интеграция

```rust
// Rust LSP server използва ZIR
fn compile_and_get_diagnostics(source: &str) -> Vec<Diagnostic> {
    let compiler = zhar::v3::Compiler::new();
    let result = compiler.compile(source);
    
    if let Err(error) = result {
        vec![Diagnostic {
            range: error.range.to_lsp(),
            severity: DiagnosticSeverity::Error,
            message: error.message,
            related_information: error.notes.iter()
                .map(|n| RelatedInformation {
                    location: n.span.to_lsp(),
                    message: n.message.clone(),
                })
                .collect(),
        }]
    } else {
        vec![]
    }
}
```

## 🔍 Autocomplete и IntelliSense

### Type-safe API улеснява autocomplete

```cpp
// IDE вижда точно какво очаква compile()
auto compiler = zhar::v3::Compiler{};
auto result = compiler.compile(source);
// IDE знае: result е std::expected<ZirProgram, Error>

if (result.has_value()) {
    auto program = result.value();
    // IDE знае: program е ZirProgram
    program.execute();  // IDE показва: execute() -> expected<void, Error>
    program.serialize_binary();  // IDE показва: serialize_binary() -> vector<uint8_t>
}
```

### Code navigation

```cpp
// IDE може да навигира лесно
namespace zhar::v3 {
    class Compiler {  // "Go to definition" работи
        compile();     // "Find usages" работи
    };
}
```

## 🐛 Debugging поддръжка

### Source maps

```cpp
// ZIR може да съдържа source maps
struct ZirProgram {
    Chunk main_chunk;
    SourceMap source_map;  // ZIR instruction → Source location
};

// Debugger може да покаже оригиналния код
debugger.set_source_map(program.source_map);
// При breakpoint в ZIR, показва оригиналния ЖАР код
```

### Structured errors за debugging

```cpp
// Error структурата улеснява debugging
Error error{
    ErrorCode::RUNTIME_DIVISION_BY_ZERO,
    Span{42, 10, 42, 15, 500, 510},
    "Деление на нула",
    {
        Note{Span{40, 5, 40, 10, 480, 490}, "Променливата 'y' е инициализирана тук"},
        Note{Span{41, 1, 41, 20, 490, 510}, "Проверка: y == 0"}
    }
};

// Debugger може да покаже:
// - Точната локация на грешката
// - Свързани места (notes)
// - Call stack с source locations
```

## 📝 Code formatting

### AST → Formatter

```cpp
// Formatter работи с AST
auto ast = parser.parse(source);
auto formatted = formatter.format(ast);  // Форматиран код

// IDE може да използва formatter за:
// - Auto-format on save
// - Format selection
// - Format on paste
```

## 🔧 Refactoring инструменти

### Rename symbol

```cpp
// Resolver предоставя информация за символи
auto resolver = zhar::v3::semantics::Resolver{};
resolver.resolve(ast);

// IDE може да:
// - Намери всички употреби на символ
// - Преименува безопасно
// - Провери за конфликти
```

### Extract function

```cpp
// AST улеснява refactoring
auto selected_ast = get_selected_ast_nodes();
auto new_function = extract_to_function(selected_ast);

// IDE може да:
// - Създаде нова функция
// - Замени избрания код с извикване
// - Провери за зависимости
```

## 📊 Metrics и анализ

### Code metrics

```cpp
// AST предоставя метрики
auto ast = parser.parse(source);
auto metrics = analyzer.analyze(ast);

// IDE може да покаже:
// - Complexity
// - Line count
// - Function count
// - Variable usage
```

## 🎁 Допълнителни IDE функции

### Hover information

```cpp
// Type information при hover
auto type = typechecker.get_type(identifier);
// IDE показва: "x: число" при hover над 'x'
```

### Go to definition

```cpp
// Resolver предоставя location информация
auto location = resolver.get_definition_location(identifier);
// IDE навигира към дефиницията
```

### Find references

```cpp
// Resolver намира всички употреби
auto references = resolver.find_references(identifier);
// IDE показва всички места където се използва
```

---

**IDE интеграции** - v3 улеснява всички IDE функции! 🚀


