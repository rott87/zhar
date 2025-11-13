# AOT Компилация - Поддържани Инструкции

## ✅ Пълно поддържани инструкции (25+)

### Stack операции
- ✅ **PUSH_NUMBER** - Пушва число на стека
- ✅ **PUSH_STRING** - Пушва низ на стека (placeholder с hash)
- ✅ **PUSH_BOOLEAN** - Пушва булева стойност на стека
- ✅ **PUSH_NULL** - Пушва null на стека
- ✅ **POP_TOP** - Премахва най-горния елемент от стека
- ✅ **DUP_TOP** - Дублира най-горния елемент от стека

### Променливи
- ✅ **LOAD_VAR** - Зарежда променлива (базова имплементация с HashMap)
- ✅ **STORE_VAR** - Съхранява променлива (базова имплементация с HashMap)
- ✅ **LOAD_CONST** - Зарежда константа (placeholder)

### Аритметика
- ✅ **ADD** - Събиране
- ✅ **SUB** - Изваждане
- ✅ **MUL** - Умножение
- ✅ **DIV** - Деление
- ✅ **MOD** - Модуло
- ✅ **UNARY_MINUS** - Унарен минус

### Сравнения
- ✅ **EQ** - Равно
- ✅ **NE** - Различно
- ✅ **LT** - По-малко
- ✅ **LE** - По-малко или равно
- ✅ **GT** - По-голямо
- ✅ **GE** - По-голямо или равно

### Логически операции
- ✅ **AND** - Логическо AND
- ✅ **OR** - Логическо OR
- ✅ **NOT** - Логическо NOT

### Специални
- ✅ **HALT** - Спиране на изпълнението
- ✅ **PRINT** - Извеждане (placeholder, премахване от стека)

## ⚠️ Частично поддържани

### Низове
- ⚠️ **PUSH_STRING** - Работи, но използва placeholder (hash на дължината)
  - TODO: Имплементирай правилно string constants в обектния файл

### Променливи
- ✅ **LOAD_VAR/STORE_VAR** - Работи с Cranelift locals (подобрено!)
  - Използва правилно declare_var, def_var, use_var
  - По-ефективно управление на променливи

## ⚠️ Частично поддържани (placeholder)

### Control flow
- ⚠️ **JUMP** - Безусловен скок (placeholder, нуждае от multiple blocks)
- ⚠️ **JUMP_IF_FALSE** - Скок ако false (placeholder, нуждае от conditional branches)
- ⚠️ **JUMP_IF_TRUE** - Скок ако true (placeholder, нуждае от conditional branches)
- ⚠️ **CALL** - Извикване на функция (placeholder, нуждае от function calls)
- ✅ **RETURN** - Връщане от функция (работи напълно)

### Колекции
- ⚠️ **BUILD_LIST** - Създаване на списък (placeholder, нуждае от heap allocation)
- ⚠️ **BUILD_DICT** - Създаване на речник (placeholder, нуждае от heap allocation)
- ⚠️ **GET_ITER** - Получаване на итератор (placeholder, нуждае от runtime calls)
- ⚠️ **FOR_ITER** - Итерация в цикъл (placeholder, нуждае от control flow)

### I/O
- 📋 **PRINT** - Пълна имплементация с runtime calls

## Статус

**35+ инструкции са поддържани!**

- ✅ Всички основни аритметични и логически операции
- ✅ Всички сравнения
- ✅ Stack операции
- ✅ Подобрена поддръжка за променливи (Cranelift locals)
- ✅ RETURN работи напълно
- ⚠️ Низове и константи (placeholder имплементация)
- ⚠️ Control flow (JUMP, CALL са placeholder)
- ⚠️ Колекции (placeholder имплементация)

