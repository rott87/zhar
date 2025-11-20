# Анализ на Горещите Пътища - String/Vec/Rc<RefCell>

## Преглед

Този документ идентифицира всички проблемни места в горещите пътища на VM, където се използват `String`, `Vec`, `Rc<RefCell>`, и `.clone()` операции.

## Критични Места в VM (vm.rs)

### 1. execute_instruction_compact() - Горещ Път

#### LoadConst (ред 436)
```rust
let value = self.constants[const_idx].clone();
self.frames[frame_idx].push(value);
```
**Проблем:** Clone на константа при всяко зареждане
**Приоритет:** 🔴 Висок
**Оптимизация:** За immutable типове (Int, Float, Bool, String) може да се използва reference или Cow<ZharValue>

#### LoadGlobal (ред 448)
```rust
self.frames[frame_idx].push(value.clone());
```
**Проблем:** Clone на глобална променлива при всяко зареждане
**Приоритет:** 🔴 Висок
**Оптимизация:** За immutable типове може да се използва reference

#### StoreGlobal (ред 466)
```rust
self.globals.insert(name.clone(), value);
```
**Проблем:** Clone на името (String)
**Приоритет:** 🟡 Среден
**Оптимизация:** String interning или &str keys с owned String storage

### 2. call_function() - Горещ Път

#### CallInfo създаване (ред 789-792)
```rust
let call_info = CallInfo {
    function_name: func.name.clone(),
    line_number: self.frames[frame_idx].pc,
    arguments: args.clone(),  // ⚠️ Clone на целия аргументен вектор
    locals: FxHashMap::default(),
};
```
**Проблем:** Clone на всички аргументи за debugging
**Приоритет:** 🟡 Среден (само в debug mode)
**Оптимизация:** Conditional compilation - само в debug builds

#### Locals създаване (ред 803-809)
```rust
let mut locals = FxHashMap::default();
for (i, param) in func.args.iter().enumerate() {
    if i < args.len() {
        locals.insert(param.clone(), args[i].clone());  // ⚠️ Двойно clone
    }
}
```
**Проблем:** Clone на параметрите и аргументите
**Приоритет:** 🔴 Висок
**Оптимизация:** Move на аргументите (args се move-ва, само param се clone-ва)

#### Frame създаване (ред 813)
```rust
let new_frame = Frame::new(func.code.clone(), locals);
```
**Проблем:** Clone на целия bytecode
**Приоритет:** 🟡 Среден
**Оптимизация:** Shared bytecode buffer или Arc<Vec<u8>>

### 3. Error Handling - Горещ Път

#### Error strings (множество места)
```rust
return Err("Constant index out of bounds".to_string());
return Err(format!("Undefined global variable: {}", name));
```
**Проблем:** String алокации при грешки
**Приоритет:** 🟢 Нисък (грешките са рядки)
**Оптимизация:** &'static str или Cow<str> за чести грешки

### 4. Builtin Functions - Горещ Път

#### builtin_min/max (ред 980, 1001)
```rust
Ok(min_val.clone())
Ok(max_val.clone())
```
**Проблем:** Clone на резултата
**Приоритет:** 🟡 Среден
**Оптимизация:** Move вместо clone (ако е възможно)

#### builtin_isinstance (ред 1116)
```rust
if let Ok(result) = builtin_isinstance(&[obj.clone(), t.clone()]) {
```
**Проблем:** Двойно clone на аргументите
**Приоритет:** 🟡 Среден
**Оптимизация:** References вместо owned values

#### builtin_input (ред 1162)
```rust
let mut input = String::new();
```
**Проблем:** String алокация
**Приоритет:** 🟢 Нисък (I/O операции са бавни)
**Оптимизация:** Pre-allocated String с capacity

## Оптимизации по Приоритет

### 🔴 Висок Приоритет

1. **LoadConst/LoadGlobal - Reference за immutable типове**
   ```rust
   // Вместо:
   let value = self.constants[const_idx].clone();
   
   // Използвай:
   match &self.constants[const_idx] {
       ZharValue::Int(_) | ZharValue::Float(_) | ZharValue::Bool(_) => {
           // Може да се използва reference или Cow
       }
       _ => {
           // Clone само за mutable типове
       }
   }
   ```

2. **call_function - Move на аргументи**
   ```rust
   // Вместо:
   locals.insert(param.clone(), args[i].clone());
   
   // Използвай:
   locals.insert(param.clone(), args.swap_remove(i));  // Move вместо clone
   ```

### 🟡 Среден Приоритет

3. **StoreGlobal - String interning**
   ```rust
   // Използвай string interning за често използвани имена
   use rustc_hash::FxHashMap;
   use std::sync::Arc;
   
   struct StringInterner {
       strings: FxHashMap<Arc<str>, Arc<str>>,
   }
   ```

4. **CallInfo - Conditional compilation**
   ```rust
   #[cfg(debug_assertions)]
   let call_info = CallInfo {
       function_name: func.name.clone(),
       arguments: args.clone(),
       // ...
   };
   ```

5. **Frame bytecode - Shared buffer**
   ```rust
   // Използвай Arc<Vec<u8>> за споделен bytecode
   bytecode: Arc<Vec<u8>>,
   ```

### 🟢 Нисък Приоритет

6. **Error strings - &'static str**
   ```rust
   // За чести грешки използвай &'static str
   const ERR_CONSTANT_OOB: &str = "Constant index out of bounds";
   ```

7. **Builtin functions - Pre-allocated buffers**
   ```rust
   // За I/O операции
   let mut input = String::with_capacity(256);
   ```

## Метрики за Очаквани Подобрения

### LoadConst/LoadGlobal
- **Текущо:** Clone на всяка константа/глобална променлива
- **След оптимизация:** Reference за immutable типове
- **Очаквано подобрение:** 30-50% намаление на алокациите

### call_function
- **Текущо:** Clone на всички аргументи и параметри
- **След оптимизация:** Move на аргументи, clone само на параметри
- **Очаквано подобрение:** 40-60% намаление на алокациите

### Общо
- **Очаквано подобрение:** 25-40% намаление на алокациите в горещите пътища
- **Очаквано подобрение на скоростта:** 10-20% по-бързо изпълнение

## План за Имплементация

### Фаза 1: Висок Приоритет (1-2 дни)
- [ ] Оптимизация на LoadConst/LoadGlobal с references
- [ ] Оптимизация на call_function с move semantics

### Фаза 2: Среден Приоритет (2-3 дни)
- [ ] String interning за глобални имена
- [ ] Conditional compilation за CallInfo
- [ ] Shared bytecode buffer

### Фаза 3: Нисък Приоритет (1 ден)
- [ ] Error string оптимизации
- [ ] Pre-allocated buffers за I/O

## Тестване

След всяка оптимизация:
- [ ] Функционални тестове - всички тестове минават
- [ ] Benchmark тестове - измерване на производителност
- [ ] Memory profiling - проверка за memory leaks

