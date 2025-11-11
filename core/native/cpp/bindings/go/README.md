# ЖАР v3 Go Bindings

Safe Go wrapper над C ABI чрез cgo.

## Използване

```go
package main

import (
    "fmt"
    "zhar/bindings/go"
)

func main() {
    fmt.Printf("Zhar v3 version: %s\n", zhar.Version())
    
    compiler, err := zhar.NewCompiler()
    if err != nil {
        panic(err)
    }
    defer compiler.Close()
    
    program, err := compiler.Compile("1 + 2")
    if err != nil {
        panic(err)
    }
    defer program.Close()
    
    err = program.Execute()
    if err != nil {
        panic(err)
    }
}
```

## Build

```bash
cd bindings/go
go build
```

## Зависимости

- `libzhar_core_v3.so` трябва да е в `LD_LIBRARY_PATH` или в същата директория
- CGO трябва да е enabled
