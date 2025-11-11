# Unicode специфики - ЖАР

Този документ описва Unicode специфики, които често се пропускат, но са критични за правилна работа с Unicode текст.

**Версия:** 1.0  
**Дата:** ноември 2025  
**Статус:** ✅ Имплементиран

---

## 1. Case-fold (безопасно сравнение)

### Проблем

Когато сравняваме идентификатори без регистър, **НЕ трябва да използваме `tolower()` или `upper()`**. Тези функции не са достатъчно агресивни и могат да пропуснат случаи като "Straße" vs "STRASSE".

### Решение

Използвай **case-fold** - по-агресивна форма на case-инсензитивно сравнение, която е предназначена специално за сравнения.

### Имплементация

#### Python
```python
from core.unicode_utils import case_fold, case_fold_compare

# Case-fold за сравнение
text1 = "АКО"
text2 = "ако"
if case_fold(text1) == case_fold(text2):
    print("Равни")

# Case-fold сравнение (удобна функция)
if case_fold_compare("идентификатор", "ИДЕНТИФИКАТОР"):
    print("Равни")

# Пример с "Straße"
assert case_fold("Straße") == case_fold("STRASSE")  # True
```

#### Rust
```rust
use zhar_core::unicode_utils::{case_fold, case_fold_compare};

// Case-fold за сравнение
let text1 = case_fold("АКО");
let text2 = case_fold("ако");
assert_eq!(text1, text2);

// Case-fold сравнение
assert!(case_fold_compare("идентификатор", "ИДЕНТИФИКАТОР"));

// Пример с "Straße"
assert_eq!(case_fold("Straße"), case_fold("STRASSE"));
```

#### C++
```cpp
#include "unicode_utils.h"

// Case-fold за сравнение
std::string text1 = zhar::unicode::case_fold("АКО");
std::string text2 = zhar::unicode::case_fold("ако");
if (text1 == text2) {
    std::cout << "Равни" << std::endl;
}

// Case-fold сравнение
if (zhar::unicode::case_fold_compare("идентификатор", "ИДЕНТИФИКАТОР")) {
    std::cout << "Равни" << std::endl;
}
```

### Кога да използваш case-fold

- ✅ **Сравнения на идентификатори** без регистър
- ✅ **Търсене в речници/таблици** case-insensitively
- ✅ **Хеш таблици с case-insensitive ключове**
- ❌ **НЕ използвай за display/formatting** (използвай tolower/upper за това)

### Защо не tolower()?

- `tolower()` е предназначено за display/formatting, не за сравнения
- `tolower()` може да не обработва всички Unicode случаи правилно
- `case_fold()` е по-агресивно и е предназначено специално за сравнения

---

## 2. Графемни клъстери (курсор в IDE, рязане на низове)

### Проблем

Когато работим с Unicode текст в IDE (курсор, рязане на низове), **НЕ трябва да използваме байтове или кодови точки**. Например "é" може да бъде една кодова точка (U+00E9) или две (U+0065 + U+0301).

### Решение

Използвай **графемни клъстери** - визуални единици в Unicode, които могат да съдържат множество кодови точки.

### Имплементация

#### Python
```python
from core.unicode_utils import grapheme_clusters, grapheme_length, grapheme_slice

# Раздели на графемни клъстери
text = "е\u0301"  # e + combining acute
clusters = grapheme_clusters(text)
# clusters == ["é"]

# Дължина в графемни клъстери (не в байтове!)
length = grapheme_length("ако")  # 3 (не 6 байта)

# Срез по графемни клъстери (за курсор в IDE)
slice_text = grapheme_slice("ако", 0, 2)  # "ак"
```

**Забележка:** Python изисква `regex` библиотека за пълна поддръжка:
```bash
pip install regex
```

#### Rust
```rust
use zhar_core::unicode_utils::{grapheme_clusters, grapheme_length, grapheme_slice};

// Раздели на графемни клъстери
let text = "е\u{0301}";  // e + combining acute
let clusters = grapheme_clusters(text);
// clusters == ["é"]

// Дължина в графемни клъстери
let length = grapheme_length("ако");  // 3

// Срез по графемни клъстери
let slice_text = grapheme_slice("ако", 0, Some(2));  // "ак"
```

#### C++
```cpp
#include "unicode_utils.h"

// Раздели на графемни клъстери
std::string text = "е\u0301";  // e + combining acute
auto clusters = zhar::unicode::grapheme_clusters(text);
// clusters == {"é"}

// Дължина в графемни клъстери
size_t length = zhar::unicode::grapheme_length("ако");  // 3

// Срез по графемни клъстери
std::string slice_text = zhar::unicode::grapheme_slice("ако", 0, 2);  // "ак"
```

### Кога да използваш графемни клъстери

- ✅ **Курсор в IDE** - курсорът трябва да се движи по графемни клъстери
- ✅ **Рязане на низове** - когато режеш низ, режи по графемни клъстери
- ✅ **Дължина на текст** - за потребителски интерфейс, използвай графемна дължина
- ✅ **Текстови редактори** - за правилно позициониране на курсор

### Защо не байтове или кодови точки?

- **Байтове**: "ако" има 6 байта (по 2 байта за всяка буква), но 3 графемни клъстера
- **Кодови точки**: "é" може да бъде 1 кодова точка (U+00E9) или 2 (U+0065 + U+0301), но винаги 1 графемен клъстер
- **Графемни клъстери**: Винаги съответстват на визуалните единици, които потребителят вижда

---

## 3. Сортиране (българска азбучна подредба)

### Проблем

Когато сортираме български текст, **НЕ трябва да използваме обикновено сортиране**. Българската азбучна подредба е различна от ASCII подредбата. Например "я" идва след "в", не в края.

### Решение

Използвай **ICU колации** или **locale.strxfrm/babel** за българска подредба.

### Имплементация

#### Python
```python
from core.unicode_utils import sort_bulgarian

# Сортирай по българска азбучна подредба
texts = ["я", "а", "б", "в", "г"]
sorted_texts = sort_bulgarian(texts)
# sorted_texts == ["а", "б", "в", "г", "я"]
```

**Забележка:** Python използва `locale.strxfrm` за българска подредба. Трябва да имаш настроена локализация:
```bash
# Настрой локализация
export LANG=bg_BG.UTF-8
export LC_ALL=bg_BG.UTF-8

# Или инсталирай локализация
sudo locale-gen bg_BG.UTF-8
```

#### Rust
```rust
// Rust няма вградена поддръжка за българско сортиране
// Използвай ICU колации или локализация
// За сега използвай обикновено сортиране (не е идеално)
```

#### C++
```cpp
#include "unicode_utils.h"

// Сортирай по българска азбучна подредба
std::vector<std::string> texts = {"я", "а", "б", "в", "г"};
auto sorted_texts = zhar::unicode::sort_bulgarian(texts);
// sorted_texts == {"а", "б", "в", "г", "я"}
```

### Кога да използваш българско сортиране

- ✅ **Сортиране на списъци с български текст**
- ✅ **Търсене в речници/таблици** с български ключове
- ✅ **Автодопълване** в IDE с български идентификатори
- ❌ **НЕ използвай за технически идентификатори** (може да използваш ASCII сортиране)

### Българска азбучна подредба

Българската азбучна подредба е:
```
а, б, в, г, д, е, ж, з, и, й, к, л, м, н, о, п, р, с, т, у, ф, х, ц, ч, ш, щ, ъ, ь, ю, я
```

За сравнение, ASCII подредбата е:
```
а, б, в, г, д, е, ж, з, и, й, к, л, м, н, о, п, р, с, т, у, ф, х, ц, ч, ш, щ, ъ, ь, ю, я
```

Но при обикновено сортиране, "я" идва в края, защото Unicode кодовата точка на "я" (U+044F) е по-голяма от "в" (U+0432).

---

## 4. Резюме

### Case-fold
- ✅ Винаги използвай case-fold за сравнения на идентификатори
- ❌ НЕ използвай tolower() или upper() за сравнения

### Графемни клъстери
- ✅ Винаги използвай графемни клъстери за курсор в IDE и рязане на низове
- ❌ НЕ използвай байтове или кодови точки за визуални операции

### Българско сортиране
- ✅ Винаги използвай българско сортиране за български текст
- ❌ НЕ използвай обикновено сортиране за български текст

---

## 5. Референции

### Case-fold
- [Unicode Case Folding](https://unicode.org/reports/tr21/#Case_Folding)
- [Python str.casefold()](https://docs.python.org/3/library/stdtypes.html#str.casefold)
- [Rust Unicode Case Folding](https://doc.rust-lang.org/std/primitive.char.html#method.to_lowercase)

### Графемни клъстери
- [Unicode Text Segmentation](https://unicode.org/reports/tr29/)
- [Rust unicode-segmentation](https://docs.rs/unicode-segmentation/latest/unicode_segmentation/)
- [Python regex \X pattern](https://pypi.org/project/regex/)

### Българско сортиране
- [ICU Collation](https://unicode-org.github.io/icu/userguide/collation/)
- [Python locale.strxfrm](https://docs.python.org/3/library/locale.html#locale.strxfrm)
- [Babel Locale Data](https://babel.pocoo.org/en/latest/locale/index.html)

---

**Последна актуализация:** ноември 2025  
**Версия:** 1.0  
**Автор:** ЖАР Team

