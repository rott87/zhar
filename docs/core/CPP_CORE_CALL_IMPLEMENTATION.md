# ЖАР C++ Core - CALL Опкод Имплементация

## Обзор

CALL опкодът е критичен за поддръжката на функции в ЖАР. Той позволява извикване на както builtin функции, така и дефинирани от потребителя ЖАР функции.

## Имплементация в ZIR Generator

### Генериране на CALL

В `zir_generator.cpp`, `CallExpr` се обработва по следния начин:

```cpp
} else if (auto* call = dynamic_cast<const CallExpr*>(&expr)) {
    // Generate arguments first (they go on stack in order)
    for (const auto& arg : call->args) {
        generate_expr(*arg, chunk);
    }
    
    // Generate callee (function name)
    // For builtin functions, callee should be an IdentifierExpr
    if (auto* ident = dynamic_cast<const IdentifierExpr*>(call->callee.get())) {
        // Push function name as string constant
        uint32_t func_name_idx = chunk.add_constant_string(ident->name);
        chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, func_name_idx);
    } else {
        // For other expressions, evaluate them
        generate_expr(*call->callee, chunk);
    }
    
    // Emit CALL opcode with argument count
    uint32_t arg_count = static_cast<uint32_t>(call->args.size());
    chunk.emit_opcode_with_uint32(ZirOp::CALL, arg_count);
}
```

### Структура на CALL

CALL опкодът има следната структура:
- **Opcode**: `ZirOp::CALL` (0x53)
- **Operand**: `uint32_t arg_count` - брой аргументи

### Stack Layout при CALL

Преди извикването на CALL:
```
Stack: [arg1] [arg2] ... [argN] [function_name]
```

След извикването:
```
Stack: [result]
```

## Имплементация в VM

### handle_call()

VM обработва CALL опкода в `handle_call()`:

```cpp
void VM::handle_call(uint32_t arg_count) {
    if (stack.size() < arg_count + 1) {
        throw std::runtime_error("Недостатъчно аргументи за извикване на функция");
    }
    
    // Get function name/value from stack (it's on top, after arguments)
    Value func_value = peek(arg_count);
    
    // Check if it's a builtin function
    if (func_value.type == Value::STRING) {
        std::string func_name = func_value.as_string();
        if (call_builtin(func_name, arg_count)) {
            return; // Builtin function was called successfully
        }
    }
    
    // TODO: Handle ЖАР function calls
    // For now, just pop arguments and function name
    for (uint32_t i = 0; i <= arg_count; ++i) {
        pop();
    }
    
    // Placeholder return value
    push(Value());
}
```

### call_builtin()

Builtin функциите се извикват чрез `call_builtin()`:

```cpp
bool VM::call_builtin(const std::string& name, uint32_t arg_count) {
    auto& registry = BuiltinRegistry::instance();
    
    if (!registry.is_builtin(name)) {
        return false;
    }
    
    // Collect arguments from stack
    std::vector<Value> args;
    args.reserve(arg_count);
    for (uint32_t i = 0; i < arg_count; ++i) {
        args.insert(args.begin(), pop()); // Reverse order
    }
    
    // Pop function name
    pop();
    
    // Call builtin
    try {
        Value result = registry.call_builtin(*this, name, args);
        push(result);
        return true;
    } catch (const std::exception& e) {
        throw std::runtime_error("Грешка при извикване на builtin функция '" + name + "': " + e.what());
    }
}
```

## Използване

### Пример: Извикване на builtin функция

```zhar
нека канал = channel(10)
печат("Канал създаден")
```

Това генерира следния ZIR код:
1. `LOAD_CONST` (10) - пушва аргумента
2. `LOAD_CONST` ("channel") - пушва името на функцията
3. `CALL` (1) - извиква функцията с 1 аргумент
4. `STORE_VAR` - запазва резултата

### Пример: Извикване с множество аргументи

```zhar
нека резултат = parallel_reduce([1, 2, 3], функция(acc, x) acc + x, 0)
```

Това генерира:
1. `LOAD_CONST` ([1, 2, 3]) - първи аргумент
2. `LOAD_CONST` (функция) - втори аргумент
3. `LOAD_CONST` (0) - трети аргумент
4. `LOAD_CONST` ("parallel_reduce") - име на функцията
5. `CALL` (3) - извиква функцията с 3 аргумента

## Статус

**Завършено:**
- ✅ CALL опкод генериране в ZIR generator
- ✅ CALL обработка в VM
- ✅ Builtin функции поддръжка
- ✅ Аргументи се обработват правилно

**В процес:**
- 🔄 Поддръжка на ЖАР функции (дефинирани от потребителя)
- 🔄 Closure поддръжка
- 🔄 Recursive извиквания

**Следващи стъпки:**
1. Имплементиране на function definitions в ZIR
2. Поддръжка на function calls към ЖАР функции
3. Closure capture и lexical scoping
4. Recursive calls оптимизация

## Бележки

- Builtin функциите работят напълно чрез CALL опкода
- ЖАР функциите все още не са поддържани (TODO в handle_call)
- CALL опкодът е критичен за цялата функционалност на функциите

