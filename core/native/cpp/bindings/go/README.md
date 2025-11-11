# ЖАР C++ Core v2 - Go Bindings

## Преглед

Go говори с ЖАР C++ Core чрез **cgo** към стабилен C ABI слой. Това е предпочитаният метод за стабилност.

## Структура

### go.mod

```go
module github.com/zhar/go-bindings

go 1.21

require (
    // No external dependencies needed
)
```

### zhar.go

```go
package zhar

/*
#cgo CFLAGS: -I/usr/local/include
#cgo LDFLAGS: -L/usr/local/lib -lzhar_cpp_core
#include "ffi/c_abi.h"
#include <stdlib.h>
*/
import "C"
import (
    "errors"
    "unsafe"
)

// Error represents a compilation or execution error
type Error struct {
    Code      uint32
    StartLine uint32
    StartCol  uint32
    EndLine   uint32
    EndCol    uint32
    Message   string
}

func (e *Error) Error() string {
    return e.Message
}

// Compiler represents a ЖАР compiler instance
type Compiler struct {
    handle C.ZharCompilerHandle
}

// NewCompiler creates a new compiler instance
func NewCompiler() (*Compiler, error) {
    handle := C.zhar_compiler_create()
    if handle == nil {
        return nil, errors.New("failed to create compiler")
    }
    return &Compiler{handle: handle}, nil
}

// Close releases the compiler resources
func (c *Compiler) Close() {
    if c.handle != nil {
        C.zhar_compiler_destroy(c.handle)
        c.handle = nil
    }
}

// Compile compiles source code to a Program
func (c *Compiler) Compile(source string) (*Program, error) {
    cSource := C.CString(source)
    defer C.free(unsafe.Pointer(cSource))
    
    resultHandle := C.zhar_compile(c.handle, cSource)
    if resultHandle == nil {
        return nil, errors.New("compilation failed")
    }
    defer C.zhar_result_destroy(resultHandle)
    
    result := C.zhar_result_get(resultHandle)
    
    if result.success == 0 {
        error := result.error
        errorMsg := C.GoString(error.message)
        return nil, &Error{
            Code:      uint32(error.code),
            StartLine: uint32(error.start_line),
            StartCol:  uint32(error.start_col),
            EndLine:   uint32(error.end_line),
            EndCol:    uint32(error.end_col),
            Message:   errorMsg,
        }
    }
    
    return &Program{handle: result.program}, nil
}

// Program represents a compiled ЖАР program
type Program struct {
    handle C.ZharProgramHandle
}

// Close releases the program resources
func (p *Program) Close() {
    if p.handle != nil {
        C.zhar_program_destroy(p.handle)
        p.handle = nil
    }
}

// Execute executes the program
func (p *Program) Execute() error {
    result := C.zhar_program_execute(p.handle)
    if result != 0 {
        return errors.New("execution failed")
    }
    return nil
}

// Serialize serializes the program to ZIR v3 binary format
func (p *Program) Serialize() ([]byte, error) {
    bufferSize := 1024 * 1024 // 1MB
    buffer := make([]byte, bufferSize)
    
    size := C.zhar_v3_zir_serialize(
        p.handle,
        (*C.uint8_t)(unsafe.Pointer(&buffer[0])),
        C.size_t(bufferSize),
    )
    
    if size == 0 {
        return nil, errors.New("serialization failed")
    }
    
    return buffer[:size], nil
}

// Version returns the library version
func Version() string {
    return C.GoString(C.zhar_version())
}

// Compile is a convenience function that compiles source code
func Compile(source string) (*Program, error) {
    compiler, err := NewCompiler()
    if err != nil {
        return nil, err
    }
    defer compiler.Close()
    
    return compiler.Compile(source)
}
```

### zhar_test.go

```go
package zhar

import (
    "testing"
)

func TestCompile(t *testing.T) {
    source := `
        нека x = 10
        печат x
    `
    
    program, err := Compile(source)
    if err != nil {
        t.Fatalf("Compilation failed: %v", err)
    }
    defer program.Close()
    
    err = program.Execute()
    if err != nil {
        t.Fatalf("Execution failed: %v", err)
    }
}

func TestSerialize(t *testing.T) {
    source := "нека x = 42"
    
    program, err := Compile(source)
    if err != nil {
        t.Fatalf("Compilation failed: %v", err)
    }
    defer program.Close()
    
    binary, err := program.Serialize()
    if err != nil {
        t.Fatalf("Serialization failed: %v", err)
    }
    
    if len(binary) == 0 {
        t.Fatal("Serialized data is empty")
    }
    
    t.Logf("Serialized size: %d bytes", len(binary))
}

func TestVersion(t *testing.T) {
    version := Version()
    if version == "" {
        t.Fatal("Version is empty")
    }
    t.Logf("Version: %s", version)
}
```

### Примерна употреба

```go
package main

import (
    "fmt"
    "log"
    
    "github.com/zhar/go-bindings/zhar"
)

func main() {
    source := `
        нека x = 10
        нека y = 20
        печат x + y
    `
    
    program, err := zhar.Compile(source)
    if err != nil {
        log.Fatalf("Compilation error: %v", err)
    }
    defer program.Close()
    
    err = program.Execute()
    if err != nil {
        log.Fatalf("Execution error: %v", err)
    }
    
    // Serialize
    binary, err := program.Serialize()
    if err != nil {
        log.Fatalf("Serialization error: %v", err)
    }
    
    fmt.Printf("Serialized size: %d bytes\n", len(binary))
    fmt.Printf("Version: %s\n", zhar.Version())
}
```

## Build

```bash
# Ensure libzhar_cpp_core is installed
export CGO_CFLAGS="-I/usr/local/include"
export CGO_LDFLAGS="-L/usr/local/lib -lzhar_cpp_core"

# Build
go build

# Test
go test -v

# Run example
go run main.go
```

## Препоръки

1. **Използвайте cgo** за стабилност
2. **Resource management** с defer/Close()
3. **Error handling** с Go errors
4. **Тестове** за всички функции
5. **Documentation** с godoc comments

## Troubleshooting

### Library not found

```bash
export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH
```

### Include path issues

```bash
export CGO_CFLAGS="-I/usr/local/include"
```

### Link issues

```bash
export CGO_LDFLAGS="-L/usr/local/lib -lzhar_cpp_core"
```

---

**Go Bindings** - Стабилен интероп с ЖАР! 🐹

