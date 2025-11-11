# ЖАР C++ Core - Frontend C ABI

Минимален C ABI слой за lexer и parser за бъдеща Rust/Go интеграция.

## Функции

### Lexer API

```c
// Tokenize source code
ZharFrontendResult zhar_lex(const char* source);

// Get tokens from result
ZharTokenArrayHandle zhar_result_get_tokens(ZharFrontendResult result);
void zhar_token_array_destroy(ZharTokenArrayHandle tokens);
```

### Parser API

```c
// Parse source code to AST
ZharFrontendResult zhar_parse(const char* source);

// Get AST from result
ZharASTHandle zhar_result_get_ast(ZharFrontendResult result);
void zhar_ast_destroy(ZharASTHandle ast);
```

## Използване

### C Example

```c
#include "ffi/c_abi_frontend.h"

// Lex
ZharFrontendResult lex_result = zhar_lex("нека x = 10");
if (lex_result.success == 1) {
    ZharTokenArrayHandle tokens = zhar_result_get_tokens(lex_result);
    // Use tokens...
    zhar_token_array_destroy(tokens);
}

// Parse
ZharFrontendResult parse_result = zhar_parse("нека x = 10");
if (parse_result.success == 1) {
    ZharASTHandle ast = zhar_result_get_ast(parse_result);
    // Use AST...
    zhar_ast_destroy(ast);
}
```

### Rust Integration (бъдеще)

```rust
// Generated with bindgen
extern "C" {
    fn zhar_lex(source: *const c_char) -> ZharFrontendResult;
    fn zhar_parse(source: *const c_char) -> ZharFrontendResult;
}
```

### Go Integration (бъдеще)

```go
/*
#cgo LDFLAGS: -L${SRCDIR}/../../build-Release -lzhar_core_v3
#include "ffi/c_abi_frontend.h"
*/
import "C"

func Lex(source string) (*TokenArray, error) {
    cSource := C.CString(source)
    defer C.free(unsafe.Pointer(cSource))
    
    result := C.zhar_lex(cSource)
    if result.success == 1 {
        return &TokenArray{handle: result.tokens}, nil
    }
    return nil, convertError(result.error)
}
```

## Структури

### ZharToken

```c
typedef struct {
    uint16_t kind;          // TokenKind
    const char* value;       // Token value
    uint32_t start_line;
    uint32_t start_col;
    uint32_t end_line;
    uint32_t end_col;
    uint32_t start_pos;     // Byte offset
    uint32_t end_pos;       // Byte offset
} ZharToken;
```

### ZharFrontendResult

```c
typedef struct {
    int success;            // 1 = success, 0 = error
    union {
        ZharTokenArrayHandle tokens;  // Valid if success == 1 (lex)
        ZharASTHandle ast;            // Valid if success == 1 (parse)
    };
    ZharError error;        // Valid if success == 0
} ZharFrontendResult;
```

## Генериране на bindings

### cbindgen (Rust)

```bash
cd core/native/cpp
cbindgen --config cbindgen.toml --output include/zhar_cpp_core_abi.h
```

### bindgen (Rust)

```rust
bindgen::Builder::default()
    .header("include/zhar_cpp_core_abi.h")
    .generate()
    .unwrap()
    .write_to_file("src/bindings.rs");
```

### cgo (Go)

```go
// #cgo CFLAGS: -I${SRCDIR}/../../core/native/cpp
// #cgo LDFLAGS: -L${SRCDIR}/../../build-Release -lzhar_core_v3
// #include "ffi/c_abi_frontend.h"
import "C"
```

## Бележки

- Всички handles са opaque pointers за безопасност
- Caller трябва да освобождава ресурси с `*_destroy()` функции
- Error messages са owned от handle-а, не трябва да се освобождават отделно
- Thread-safe: всеки thread трябва да създава свой compiler/parser handle

