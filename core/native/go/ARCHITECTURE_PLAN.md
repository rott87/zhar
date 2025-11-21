# Go Ядро - Архитектурен План за Актуализация

**Версия:** 2.2.0  
**Дата:** 2025-01-XX  
**Статус:** 🚧 В процес на имплементация

---

## 📋 Етап 0 - Оценка на текущото състояние

### Текущо състояние

**Съществуващи файлове:**
- `kernels.go` - Един файл с математически операции (613 реда)
- 11 експортирани C функции за математически операции
- Базови тестове и build система

**Липсващи компоненти:**
- ❌ IR/ZIR структури и типове
- ❌ VM/интерпретатор
- ❌ Runtime система (памет, типове, GC)
- ❌ FFI слой за интеграция
- ❌ Embed API за вграждане
- ❌ Task scheduler за паралелизъм

**Архитектурен дълг:**
- Всичко е в един `package main` файл
- Няма разделение на пакети
- Няма структурирана архитектура
- Липсва VM и IR поддръжка

---

## 🏗️ Етап 1 - Преструктуриране

### Нова структура на пакетите

```
core/native/go/
├── kernels.go                    # Старо (запазено за съвместимост)
├── core_go/                      # Нова структура
│   ├── ir/                       # IR/ZIR структури
│   │   ├── types.go             # IR типове и структури
│   │   ├── instructions.go      # Инструкции и опкодове
│   │   ├── module.go            # Module структура
│   │   └── serializer.go        # IR serialization
│   ├── vm/                       # Виртуална машина
│   │   ├── vm.go                # Основен VM
│   │   ├── stack.go             # Stack операции
│   │   ├── frame.go              # Stack frames
│   │   └── executor.go           # Instruction executor
│   ├── runtime/                   # Runtime система
│   │   ├── value.go             # Value типове
│   │   ├── memory.go            # Memory management
│   │   ├── types.go             # ЖАР типове
│   │   └── gc.go                # GC интеграция
│   ├── ffi/                      # FFI слой
│   │   ├── c_abi.go             # C ABI интерфейс
│   │   ├── rust.go              # Rust интеграция
│   │   └── python.go            # Python интеграция
│   ├── parallel/                 # Паралелизъм
│   │   ├── scheduler.go         # Task scheduler
│   │   ├── task.go              # Task типове
│   │   └── channel.go           # Канали
│   └── embed/                    # Embed API
│       ├── engine.go            # Engine за вграждане
│       └── api.go                # Публично API
└── cmd/zhar-go/                  # CLI wrapper (опционално)
    └── main.go
```

---

## 🎯 Етап 2 - Профилиране и оптимизация

### CPU оптимизация

- [ ] Jump table за опкодове вместо switch
- [ ] Конкретни типове вместо interface{}
- [ ] Benchmark тестове
- [ ] pprof профилиране

### Памет оптимизация

- [ ] sync.Pool за временни структури
- [ ] Struct-of-arrays (SoA) където има смисъл
- [ ] Escape analysis оптимизация
- [ ] Memory profiling

### GC оптимизация

- [ ] Разделение на дълго/кратко живеещи обекти
- [ ] Memory arenas
- [ ] GC tuning

### Паралелизъм

- [ ] Task scheduler
- [ ] Goroutine pool
- [ ] Channel-based communication
- [ ] Stress тестове

---

## 🔗 Етап 3 - Интеграция

### IR спецификация

- [ ] Общ IR формат (JSON/MsgPack/Protobuf)
- [ ] IR loader/serializer
- [ ] Cross-core compatibility

### Rust/C++ интеграция

- [ ] C ABI интерфейс
- [ ] IPC/RPC протокол
- [ ] gRPC поддръжка

### Python интеграция

- [ ] gRPC server
- [ ] Subprocess integration
- [ ] Python API

---

## 📊 Етап 4 - Финално изглаждане

- [ ] Hot-path оптимизация
- [ ] Реални ЖАР програми тестове
- [ ] Performance сравнение
- [ ] Документация

---

## 🚀 Имплементационен план

### Фаза 1: Базова структура (Текуща)
- [x] Създаване на пакетна структура
- [ ] Базови типове и интерфейси
- [ ] Минимален VM

### Фаза 2: Core функционалност
- [ ] IR структури
- [ ] VM изпълнение
- [ ] Runtime система

### Фаза 3: Оптимизация
- [ ] CPU оптимизации
- [ ] Memory оптимизации
- [ ] GC tuning

### Фаза 4: Паралелизъм
- [ ] Task scheduler
- [ ] Goroutine pool
- [ ] Stress тестове

### Фаза 5: Интеграция
- [ ] FFI слой
- [ ] IR compatibility
- [ ] Cross-core support

---

*Последна актуализация: 2025-01-XX*

