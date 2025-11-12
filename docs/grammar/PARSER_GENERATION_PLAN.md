# ЖАР v3 - План за автогенериране на парсера

**Версия:** v3.0.0  
**Дата:** 2024-11-12  
**Статус:** 📋 **ПЛАН** - Автогенериране или Pratt parser със стабилни тестове

## Преглед

Този документ описва плана за финализиране на парсера чрез:
1. Автогенериране от EBNF граматиката
2. ИЛИ Pratt parser със стабилни тестове

## Текущо състояние

### Имплементации

- ✅ **Python (Recursive Descent):** `core/parser.py`
- ✅ **Python (Pratt):** `core/syntax/parser.py`
- ✅ **C++ (Recursive Descent):** `core/native/cpp/frontend/parser/`
- ✅ **Rust (Recursive Descent):** `rust_core/src/grammar/parser.rs`

### Проблеми

- ⚠️ **Несинхронизирани имплементации** - Различни парсери могат да дават различни резултати
- ⚠️ **Липсват стабилни тестове** - Няма comprehensive test suite за precedence
- ⚠️ **Ръчно поддържане** - Промени в граматиката изискват ръчна актуализация на всички парсери

## Опции

### Опция 1: Автогенериране от EBNF

**Предимства:**
- ✅ Един източник на истина (EBNF)
- ✅ Автоматична синхронизация
- ✅ По-малко код за поддръжка

**Недостатъци:**
- ❌ Сложна имплементация
- ❌ По-трудно за debugging
- ❌ Може да генерира неефективен код

**Инструменти:**
- ANTLR4
- Bison/Yacc
- Pest (Rust)
- Custom generator

### Опция 2: Pratt Parser със стабилни тестове

**Предимства:**
- ✅ Проста имплементация
- ✅ Лесно за разбиране и debugging
- ✅ Ефективен код
- ✅ Стабилни тестове гарантират коректност

**Недостатъци:**
- ⚠️ Ръчно поддържане (но с тестове)
- ⚠️ Трябва да се синхронизират имплементациите

**Имплементация:**
- Pratt parser с binding powers
- Comprehensive test suite
- Golden tests за всички precedence случаи

## Препоръка: Pratt Parser със стабилни тестове

**Причини:**
1. Вече имаме работи Pratt parser (`core/syntax/parser.py`)
2. По-просто за поддръжка
3. Стабилните тестове гарантират коректност
4. По-лесно за debugging

## План за имплементация

### Phase 1: Финализиране на EBNF и Precedence

**Статус:** ✅ Завършено

- ✅ Финален EBNF (`docs/grammar/EBNF_FINAL.md`)
- ✅ Precedence таблица (`docs/grammar/PRECEDENCE_TABLE.md`)

### Phase 2: Стандартизиране на Pratt Parser

**Статус:** ⏳ В процес

1. **Стандартизиране на binding powers**
   - [ ] Дефиниране на стандартни LBP/RBP стойности
   - [ ] Документиране на всички оператори
   - [ ] Синхронизиране на всички имплементации

2. **Унифициране на Pratt parser API**
   - [ ] Стандартен интерфейс за всички имплементации
   - [ ] Документация на API
   - [ ] Примери за използване

### Phase 3: Стабилни тестове

**Статус:** ⏳ Планирано

1. **Golden tests за precedence**
   - [ ] Тестове за всички operator combinations
   - [ ] Тестове за associativity
   - [ ] Тестове за edge cases

2. **Comprehensive test suite**
   - [ ] Unit тестове за всеки operator
   - [ ] Integration тестове за complex expressions
   - [ ] Regression тестове

3. **Test infrastructure**
   - [ ] Golden test framework
   - [ ] Test generation от EBNF
   - [ ] Automated test running

### Phase 4: Синхронизация на имплементации

**Статус:** ⏳ Планирано

1. **Python**
   - [ ] Актуализиране на Pratt parser
   - [ ] Преминаване на всички тестове
   - [ ] Документация

2. **C++**
   - [ ] Имплементиране на Pratt parser (или актуализиране на recursive descent)
   - [ ] Преминаване на всички тестове
   - [ ] Документация

3. **Rust**
   - [ ] Имплементиране на Pratt parser
   - [ ] Преминаване на всички тестове
   - [ ] Документация

## Стандартни Binding Powers

### Таблица

| Оператор | LBP | RBP | Асоциативност | Описание |
|----------|-----|-----|---------------|----------|
| `=` | 1 | 1 | Right | Assignment |
| `или` | 2 | 2 | Left | Logical OR |
| `и` | 3 | 3 | Left | Logical AND |
| `==`, `!=` | 4 | 4 | Left | Equality |
| `<`, `<=`, `>`, `>=` | 5 | 5 | Left | Comparison |
| `+`, `-` (binary) | 6 | 6 | Left | Term |
| `*`, `/`, `%` | 7 | 7 | Left | Factor |
| `-`, `не`, `!` (unary) | 8 | 8 | Right | Unary |
| `()`, `[]`, `.` | 9 | 9 | Left | Call/Index/Attribute |
| Primary | 10 | 10 | N/A | Literals, identifiers |

### Специални случаи

- **Function call (`()`):** LBP = 40 (висок приоритет)
- **Attribute access (`.`):** LBP = 45 (най-висок приоритет)
- **Assignment (`=`):** RBP = 1 (right-associative)

## Test Strategy

### Golden Tests

Създайте golden tests за всички precedence случаи:

```python
# tests/grammar/test_precedence_golden.py

GOLDEN_TESTS = [
    # Arithmetic
    ("10 + 20 * 30", "((10) + ((20) * (30)))"),
    ("10 * 20 + 30", "(((10) * (20)) + (30))"),
    
    # Logical
    ("a и b или c", "(((a) и (b)) или (c))"),
    ("a или b и c", "((a) или ((b) и (c)))"),
    
    # Comparison
    ("x >= 0 и x < 100", "(((x) >= (0)) и ((x) < (100)))"),
    
    # Assignment
    ("x = y = 10", "((x) = ((y) = (10)))"),
    
    # Unary
    ("- -x", "(-(-(x)))"),
    ("не не x", "(не(не(x)))"),
    
    # Call/Index
    ("f()()", "(((f)())())"),
    ("a[0][1]", "(((a)[(0)])[(1)])"),
    ("obj.field.method()", "((((obj).(field)).(method))())"),
]
```

### Comprehensive Test Suite

```python
# tests/grammar/test_precedence_comprehensive.py

class TestPrecedence:
    def test_arithmetic_precedence(self):
        """Test arithmetic operator precedence"""
        pass
    
    def test_logical_precedence(self):
        """Test logical operator precedence"""
        pass
    
    def test_associativity(self):
        """Test operator associativity"""
        pass
    
    def test_complex_expressions(self):
        """Test complex expressions with multiple operators"""
        pass
```

## Имплементация на Pratt Parser

### Python Reference Implementation

```python
# core/parser_pratt.py

class PrattParser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
    
    def lbp(self, token):
        """Left Binding Power"""
        # Implementation based on PRECEDENCE_TABLE.md
        pass
    
    def rbp(self, token):
        """Right Binding Power"""
        # Implementation based on PRECEDENCE_TABLE.md
        pass
    
    def expr_bp(self, min_bp):
        """Parse expression with minimum binding power"""
        # Standard Pratt parser algorithm
        pass
```

### C++ Implementation

```cpp
// core/native/cpp/frontend/parser/pratt_parser.h

class PrattParser {
public:
    int lbp(const Token& token) const;
    int rbp(const Token& token) const;
    std::unique_ptr<ast::Expr> expr_bp(int min_bp);
};
```

### Rust Implementation

```rust
// rust_core/src/grammar/pratt_parser.rs

pub struct PrattParser {
    tokens: Vec<Token>,
    current: usize,
}

impl PrattParser {
    fn lbp(&self, token: &Token) -> i32;
    fn rbp(&self, token: &Token) -> i32;
    fn expr_bp(&mut self, min_bp: i32) -> Result<Expr>;
}
```

## Тестване

### Unit Tests

```bash
# Test precedence for each operator
pytest tests/grammar/test_precedence_unit.py -v
```

### Golden Tests

```bash
# Test against golden files
pytest tests/grammar/test_precedence_golden.py -v
```

### Integration Tests

```bash
# Test full parsing pipeline
pytest tests/grammar/test_precedence_integration.py -v
```

## Документация

### Референции

- **EBNF Final:** `docs/grammar/EBNF_FINAL.md`
- **Precedence Table:** `docs/grammar/PRECEDENCE_TABLE.md`
- **Parser Generation Plan:** `docs/grammar/PARSER_GENERATION_PLAN.md` (този документ)

### Имплементации

- **Python:** `core/parser_pratt.py` (създава се)
- **C++:** `core/native/cpp/frontend/parser/pratt_parser.h` (създава се)
- **Rust:** `rust_core/src/grammar/pratt_parser.rs` (създава се)

## Заключение

Препоръчва се **Pratt Parser със стабилни тестове** като решение за финализиране на парсера. Това осигурява:
- ✅ Простота и разбираемост
- ✅ Ефективност
- ✅ Стабилност чрез тестове
- ✅ Лесно поддържане

---

**Последна актуализация:** 2024-11-12  
**Версия:** v3.0.0

