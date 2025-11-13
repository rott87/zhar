# LSP интеграция с v3 ядро

## Преглед

Този документ описва интеграцията на LSP сървъра с v3 C++ ядрото за production-ready функционалност.

## Архитектура

```
┌─────────────────┐
│  LSP Server     │
│   (Rust)        │
└────────┬────────┘
         │
         │ ParserBridge
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌────────┐ ┌──────────┐
│ v3     │ │ Python   │
│ Bridge │ │ Parser   │
│ (FFI)  │ │ (Fallback)│
└───┬────┘ └──────────┘
    │
    │ C ABI
    │
┌───▼────────────┐
│ v3 C++ Core    │
│ (libzhar_v3.so)│
└────────────────┘
```

## Приоритет

1. **v3 ядро** (ако е налично) - production-ready, високопроизводително
2. **Python парсер** (fallback) - за development и когато v3 не е налично

## Текущо състояние

### ✅ Завършено

- [x] Създаден `v3_bridge.rs` модул
- [x] Интегриран в `ParserBridge` с fallback логика
- [x] Обновен `server.rs` да използва новия `ParserBridge::new()`

### ⚠️ В процес

- [ ] C ABI имплементация за v3 frontend (lex/parse)
- [ ] Зареждане на `libzhar_core_v3.so` динамично
- [ ] FFI bindings за v3 C ABI функции
- [ ] Тестване на интеграцията

### 📋 TODO

1. **C ABI за v3 frontend**
   - Имплементиране на `zhar_lex()` и `zhar_parse()` в C++ ядрото
   - Експортиране на функциите в `libzhar_core_v3.so`

2. **Rust FFI bindings**
   - Използване на `bindgen` или ръчно писане на bindings
   - Безопасни Rust wrappers за C функциите

3. **Динамично зареждане**
   - Проверка за наличност на `libzhar_core_v3.so`
   - Зареждане на библиотеката по време на изпълнение
   - Graceful fallback ако библиотеката не е налична

4. **Интеграция в LSP handlers**
   - Diagnostics handler - използва v3 parser за грешки
   - Semantic tokens handler - използва v3 lexer за tokens
   - Symbols handler - извличане от v3 AST

## Файлове

- `lsp/src/v3_bridge.rs` - Rust bridge към v3 C++ ядро
- `lsp/src/parser_bridge.rs` - Unified bridge с fallback логика
- `core/native/cpp/ffi/c_abi_frontend.h` - C ABI дефиниции
- `core/native/cpp/ffi/c_abi_v3.h` - v3 C ABI дефиниции

## Следващи стъпки

1. Имплементиране на C ABI функции в C++ ядрото
2. Създаване на Rust FFI bindings
3. Тестване на интеграцията
4. Performance benchmarking (v3 vs Python parser)

## Бележки

- v3 bridge в момента винаги връща `available = false` докато C ABI не е готов
- Fallback към Python парсер работи автоматично
- Няма breaking changes - всичко работи както преди

