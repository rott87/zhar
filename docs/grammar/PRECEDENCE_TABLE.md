# ЖАР v3 - Operator Precedence Table

**Версия:** v3.0.0-final  
**Дата:** 2024-11-12  
**Статус:** ✅ **ФИНАЛИЗИРАН** - Референция за парсера

## Преглед

Тази таблица дефинира финализираните operator precedence правила за ЖАР v3.

## Precedence Table

| Приоритет | Оператор | Асоциативност | Описание | Пример |
|-----------|----------|---------------|----------|--------|
| **1** (най-нисък) | `=` | Right | Assignment | `x = y = 10` |
| **2** | `или` | Left | Logical OR | `a или b или c` |
| **3** | `и` | Left | Logical AND | `a и b и c` |
| **4** | `==`, `!=` | Left | Equality | `a == b != c` |
| **5** | `<`, `<=`, `>`, `>=` | Left | Comparison | `a < b <= c` |
| **6** | `+`, `-` | Left | Addition, Subtraction | `a + b - c` |
| **7** | `*`, `/`, `%` | Left | Multiplication, Division, Modulo | `a * b / c` |
| **8** | `-`, `не`, `!` | Right | Unary negation, NOT | `-x`, `не y` |
| **9** | `()`, `[]`, `.` | Left | Function call, Indexing, Attribute access | `f()`, `a[0]`, `obj.field` |
| **10** (най-висок) | Literals, Identifiers, `()` | N/A | Primary expressions | `10`, `x`, `(expr)` |

## Детайлна таблица

### 1. Assignment (Right-associative)

```
x = y = 10  →  x = (y = 10)
```

**Оператори:**
- `=`

### 2. Logical OR (Left-associative)

```
a или b или c  →  ((a или b) или c)
```

**Оператори:**
- `или`

### 3. Logical AND (Left-associative)

```
a и b и c  →  ((a и b) и c)
```

**Оператори:**
- `и`

### 4. Equality (Left-associative)

```
a == b != c  →  ((a == b) != c)
```

**Оператори:**
- `==`
- `!=`

### 5. Comparison (Left-associative)

```
a < b <= c  →  ((a < b) <= c)
```

**Оператори:**
- `<`
- `<=`
- `>`
- `>=`

### 6. Term (Left-associative)

```
a + b - c  →  ((a + b) - c)
```

**Оператори:**
- `+`
- `-`

### 7. Factor (Left-associative)

```
a * b / c  →  ((a * b) / c)
```

**Оператори:**
- `*`
- `/`
- `%`

### 8. Unary (Right-associative)

```
- -x  →  -(-x)
не не x  →  не(не x)
```

**Оператори:**
- `-` (unary minus)
- `не` (logical NOT)
- `!` (logical NOT)

### 9. Call/Index/Attribute (Left-associative)

```
f()()  →  (f())()
a[0][1]  →  (a[0])[1]
obj.field.method()  →  ((obj.field).method)()
```

**Оператори:**
- `()` (function call)
- `[]` (indexing, slicing)
- `.` (attribute access)

### 10. Primary (N/A)

```
10
"hello"
x
(expr)
```

**Елементи:**
- Literals (numbers, strings, booleans, null, lists, dicts)
- Identifiers
- Parenthesized expressions

## Pratt Parser Binding Powers

За Pratt parser имплементация, използвайте следните binding powers:

| Приоритет | LBP (Left Binding Power) | RBP (Right Binding Power) | Оператор |
|-----------|--------------------------|---------------------------|----------|
| 1 | 1 | 1 | `=` (assignment) |
| 2 | 2 | 2 | `или` |
| 3 | 3 | 3 | `и` |
| 4 | 4 | 4 | `==`, `!=` |
| 5 | 5 | 5 | `<`, `<=`, `>`, `>=` |
| 6 | 6 | 6 | `+`, `-` (binary) |
| 7 | 7 | 7 | `*`, `/`, `%` |
| 8 | 8 | 8 | `-`, `не`, `!` (unary) |
| 9 | 9 | 9 | `()`, `[]`, `.` |
| 10 | 10 | 10 | Primary |

### Специални случаи

- **Assignment (`=`):** RBP = 1 (right-associative)
- **Unary (`-`, `не`, `!`):** RBP = 8 (right-associative)
- **Function call (`()`):** LBP = 40 (висок приоритет)
- **Attribute access (`.`):** LBP = 45 (най-висок приоритет)

## Примери

### Пример 1: Аритметика

```zhar
нека x = 10 + 20 * 30
```

**Parse tree:**
```
=
├── x
└── +
    ├── 10
    └── *
        ├── 20
        └── 30
```

**Оценка:** `10 + (20 * 30) = 10 + 600 = 610`

### Пример 2: Логически оператори

```zhar
нека резултат = a и b или c и d
```

**Parse tree:**
```
=
├── резултат
└── или
    ├── и
    │   ├── a
    │   └── b
    └── и
        ├── c
        └── d
```

**Оценка:** `(a и b) или (c и d)`

### Пример 3: Сравнения

```zhar
нека валидно = x >= 0 и x < 100
```

**Parse tree:**
```
=
├── валидно
└── и
    ├── >=
    │   ├── x
    │   └── 0
    └── <
        ├── x
        └── 100
```

**Оценка:** `(x >= 0) и (x < 100)`

### Пример 4: Function calls и indexing

```zhar
нека стойност = списък[0].метод().поле
```

**Parse tree:**
```
=
├── стойност
└── .
    ├── ()
    │   └── .
    │       ├── []
    │       │   ├── списък
    │       │   └── 0
    │       └── метод
    └── поле
```

**Оценка:** `((списък[0]).метод()).поле`

## Версия

- **Precedence Table Version:** v1.0 (Final)
- **ЖАР Version:** v3.0.0
- **Git Tag:** `grammar-types-v3-freeze`

