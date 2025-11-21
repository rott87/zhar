# ЖАР Go Core v2.2.0 - Нова Архитектура

**Статус:** 🚧 В процес на разработка

---

## 📁 Структура на пакетите

```
core_go/
├── ir/              # IR/ZIR структури и типове
├── vm/              # Виртуална машина
├── runtime/         # Runtime система (памет, типове, GC)
├── ffi/             # FFI слой за интеграция
├── parallel/        # Паралелизъм и task scheduler
└── embed/           # Embed API за вграждане
```

---

## 🎯 Ключови подобрения

### 1. Ясна пакетна структура

- **Разделение на отговорности** - всеки пакет има ясна роля
- **Минимални зависимости** - строги интерфейси между пакетите
- **Лесно разширяване** - нова функционалност се добавя лесно

### 2. Оптимизация за производителност

- **Конкретни типове** - вместо `interface{}` използваме конкретни структури
- **Pre-allocated структури** - stack, frames, pools
- **Object pooling** - `sync.Pool` за често създавани обекти
- **Struct-of-arrays** - където има смисъл за cache locality

### 3. Паралелизъм

- **Task scheduler** - goroutine-based task execution
- **Typed channels** - type-safe комуникация между задачи
- **Worker pool** - ефективно използване на CPU cores

### 4. Embed API

- **Просто API** - `EvalIR()` за изпълнение на IR модули
- **Value wrapper** - удобни методи за достъп до резултати
- **Engine** - за по-сложни сценарии

---

## 🚀 Използване

### Базово използване

```go
package main

import (
    "fmt"
    "core_go/embed"
    "core_go/ir"
)

func main() {
    // Създаване на прост IR модул
    module := ir.NewModule("test")
    
    // Добавяне на функция
    fn := ir.Function{
        Name: "main",
        Arity: 0,
        Instructions: []ir.Instruction{
            {Opcode: ir.OpLoadConst, Arg1: 0},
            {Opcode: ir.OpHalt},
        },
        Constants: []ir.Constant{
            {Type: ir.TypeInt, Value: int64(42)},
        },
    }
    module.AddFunction(fn)
    
    // Изпълнение
    engine := embed.NewEngine()
    result, err := engine.EvalIR(module)
    if err != nil {
        panic(err)
    }
    
    fmt.Println("Result:", result)
}
```

### Task Scheduler

```go
package main

import (
    "core_go/parallel"
)

func main() {
    scheduler := parallel.NewScheduler(4) // 4 workers
    scheduler.Start()
    
    // Submit tasks
    scheduler.SubmitFunc(func() (interface{}, error) {
        // Do work
        return "result", nil
    })
    
    // Get results
    for result := range scheduler.Results() {
        fmt.Println("Result:", result.Result)
    }
    
    scheduler.Shutdown()
}
```

---

## 📊 Статус на имплементацията

### ✅ Завършено

- [x] Пакетна структура
- [x] IR типове и структури
- [x] Runtime Value система
- [x] Базов VM с аритметични операции
- [x] Task scheduler
- [x] Embed API (базов)

### 🚧 В процес

- [ ] Пълна instruction set имплементация
- [ ] IR serialization/deserialization
- [ ] Benchmark тестове
- [ ] Оптимизации

### 📋 TODO

- [ ] Пълна FFI имплементация
- [ ] IR формат спецификация
- [ ] Интеграция с Rust/C++/Python
- [ ] Документация

---

## 🔧 Build

```bash
cd core/native/go/core_go

# Build всички пакети
go build ./...

# Run тестове
go test ./...

# Benchmark
go test -bench=. ./...
```

---

## 📚 Документация

- `ARCHITECTURE_PLAN.md` - Архитектурен план
- `IMPLEMENTATION_STATUS.md` - Статус на имплементацията
- `../ARCHITECTURE_PLAN.md` - Общ план за актуализация

---

*Последна актуализация: 2025-01-XX*

