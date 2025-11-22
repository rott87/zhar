# VM Инварианти - Спецификация

Този документ дефинира **договора** за това какво никога не трябва да се чупи в VM (Virtual Machine) на ЖАР.

## 1. Стек (Stack) Инварианти

### 1.1. Дължина на стека
- **Инвариант**: Дължината на стека никога не може да бъде отрицателна
- **Проверка**: `assert len(stack) >= 0` (винаги трябва да е вярно, но се проверява за яснота)
- **Максимална дължина**: `MAX_STACK_SIZE = 10_000` елемента
- **Проверка**: `assert len(stack) <= MAX_STACK_SIZE` преди всяко `push()`

### 1.2. Операции за четене от стека
- **Инвариант**: Никоя инструкция не може да чете повече елементи, отколкото са налични в стека
- **Проверка**: Преди всяка операция `pop()` или `peek(offset)`:
  - `assert len(stack) >= required_count` за `pop()`
  - `assert len(stack) > offset` за `peek(offset)`
- **Примери**:
  - Бинарна операция (ADD, SUB, MUL, DIV): изисква минимум 2 елемента
  - Унарна операция (NEG, NOT): изисква минимум 1 елемент
  - CALL с N аргумента: изисква минимум N+1 елемента (N аргумента + функцията)

### 1.3. Call Stack дълбочина
- **Инвариант**: Максимална дълбочина на call stack е `MAX_CALL_STACK_DEPTH = 10_000` кадъра
- **Проверка**: `assert len(frames) <= MAX_CALL_STACK_DEPTH` преди всяко извикване на функция
- **При нарушение**: Хвърля се `RuntimeError` с ясно съобщение за stack overflow

## 2. Регистри / Локални променливи (Registers / Locals) Инварианти

### 2.1. Индекси в границите
- **Инвариант**: Всички индекси за достъп до локални променливи са винаги в рамките на декларираните локални променливи
- **Проверка**: 
  - Преди `LOAD_FAST(index)`: `assert 0 <= index < len(code.co_varnames)` или `assert index in locals`
  - Преди `STORE_FAST(index)`: `assert 0 <= index < len(code.co_varnames)` (ако се използва фиксиран размер)
- **Алтернативно**: Ако локалните са речник: `assert index in locals or index in code.co_varnames`

### 2.2. Инициализация на локални
- **Инвариант**: Всички локални променливи, които се използват преди присвояване, трябва да са инициализирани
- **Проверка**: При `LOAD_FAST`: `assert name in locals` или хвърляне на `NameError`

## 3. Типове (Types) Инварианти

### 3.1. Runtime Type Tagging
- **Инвариант**: Всяка VM стойност носи ясен runtime тип (tag)
- **Реализация**: Всяка стойност в стека трябва да има:
  - Ясен тип (int, float, str, bool, list, dict, function, None, etc.)
  - Възможност за проверка на типа: `type(value)` или `get_type_tag(value)`

### 3.2. Type Safety на инструкциите
- **Инвариант**: Всяка инструкция знае какви типове очаква и какви връща
- **Проверка**: Преди изпълнение на инструкция:
  - Проверка на типовете на операндите: `assert isinstance(operand, expected_type)`
  - При некоректни типове: хвърляне на `ZharTypeError` с ясно съобщение
- **Примери**:
  - `BINARY_ADD`: очаква два операнда от числови типове (int, float) или strings
  - `BINARY_MUL`: очаква два операнда от числови типове или (int, str) за повторение
  - `CALL_FUNCTION`: очаква първи операнд да е callable (function, method, builtin)

### 3.3. Type Coercion правила
- **Инвариант**: Type coercion се извършва само когато е безопасно и дефинирано
- **Проверка**: Ясни правила за кога се допуска coercion:
  - int + float → float
  - str * int → str (повторение)
  - Всички други смесвания → TypeError

## 4. Instruction Pointer (IP) Инварианти

### 4.1. IP в границите на кода
- **Инвариант**: IP винаги е в рамките на валидните инструкции
- **Проверка**: `assert 0 <= ip < len(code.instructions)` преди всяка инструкция
- **При нарушение**: Хвърляне на `IndexError` или `RuntimeError`

### 4.2. Валидни инструкции
- **Инвариант**: Всяка инструкция, която се изпълнява, трябва да е валидна opcode
- **Проверка**: `assert opcode in VALID_OPCODES` преди dispatch

## 5. Реализация на Проверките

### 5.1. Debug режим
- **В debug режим**: Всички инварианти се проверяват с `assert` навсякъде
- **Активация**: `VM.debug_mode = True` или `os.environ.get("ZHAR_VM_DEBUG", "0") == "1"`
- **Проверки**: Включват всички инварианти от секции 1-4

### 5.2. Release режим
- **В release режим**: Оставят се само най-критичните проверки:
  - Stack overflow/underflow (секция 1.1, 1.2)
  - Call stack overflow (секция 1.3)
  - IP out of bounds (секция 4.1)
- **Останалите**: Може да се пропуснат за производителност, но се препоръчва да останат поне type checks при критични операции

### 5.3. Структура на проверките
```python
# Debug режим
if DEBUG_MODE:
    assert invariant_check()
else:
    # Release режим - само критични
    if is_critical_invariant():
        assert invariant_check()
```

## 6. Константи и Лимити

```python
# Stack лимити
MAX_STACK_SIZE = 10_000
MAX_CALL_STACK_DEPTH = 10_000

# Type tags
TYPE_INT = "int"
TYPE_FLOAT = "float"
TYPE_STR = "str"
TYPE_BOOL = "bool"
TYPE_LIST = "list"
TYPE_DICT = "dict"
TYPE_FUNCTION = "function"
TYPE_NONE = "None"
TYPE_BUILTIN = "builtin"
```

## 7. Error Messages

Всички грешки при нарушение на инварианти трябва да включват:
- Ясно описание на нарушението
- Контекст (инструкция, IP, stack size, etc.)
- Предложение за корекция (ако е възможно)

## 8. Тестване

Всички инварианти трябва да се тестват:
- Unit тестове за всяка проверка
- Stress тестове за лимитите (stack overflow, call stack overflow)
- Type safety тестове за всяка инструкция

