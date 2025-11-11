# C++ Кодиращ стандарт - ЖАР

## Преглед

Този документ описва C++ стандартите за кодиране, използвани в ЖАР C++ Core. Стандартът гарантира правилна Unicode поддръжка, UTF-8 кодиране и съвместимост с базовия стандарт.

## 1. C++ стандарт и UTF-8 кодиране

### C++20/23 стандарт

```cmake
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
target_compile_features(target PUBLIC cxx_std_20)
```

### Принудително UTF-8 кодиране

**MSVC:**
```cmake
target_compile_options(target PRIVATE /utf-8)
```

**GCC/Clang:**
```cmake
target_compile_options(target PRIVATE -finput-charset=UTF-8 -fexec-charset=UTF-8)
```

## 2. Unicode помощници

### ICU4C (препоръчително)

ICU4C е препоръчителната библиотека за Unicode нормализация и колации.

**Инсталация:**
```bash
# Ubuntu/Debian
sudo apt-get install libicu-dev

# Fedora/RHEL
sudo dnf install libicu-devel

# macOS
brew install icu4c
```

**CMake конфигурация:**
```cmake
option(ZHAR_USE_ICU "Use ICU4C for Unicode normalization (recommended)" ON)
find_package(ICU REQUIRED COMPONENTS uc i18n)
target_link_libraries(target PUBLIC ICU::uc ICU::i18n)
```

**Употреба:**
```cpp
#include "unicode_utils.h"

std::string text = "ако";
std::string normalized = zhar::unicode::normalize_to_nfc(text);
```

### utfcpp (header-only fallback)

Ако ICU4C не е наличен, може да се използва utfcpp като fallback.

**CMake конфигурация:**
```cmake
option(ZHAR_USE_UTFCPP "Use utfcpp header-only library for UTF-8 (fallback)" OFF)
```

**Забележка:** utfcpp не поддържа NFC нормализация. За пълна Unicode поддръжка е необходим ICU.

## 3. Форматиране с {fmt}

{fmt} библиотеката поддържа UTF-8 безопасно форматиране.

**CMake конфигурация:**
```cmake
option(ZHAR_USE_FMT "Use {fmt} library for formatting (UTF-8 safe)" ON)
```

**Употреба:**
```cpp
#ifdef ZHAR_USE_FMT
#include <fmt/core.h>
#include <fmt/format.h>

std::string message = fmt::format("Ключова дума: {}", keyword);
fmt::print("Резултат: {}\n", result);
#endif
```

## 4. Regex с Unicode поддръжка

### PCRE2 (препоръчително)

PCRE2 поддържа Unicode regex с UCP/UTF флагове.

**Инсталация:**
```bash
# Ubuntu/Debian
sudo apt-get install libpcre2-dev

# Fedora/RHEL
sudo dnf install pcre2-devel

# macOS
brew install pcre2
```

**CMake конфигурация:**
```cmake
option(ZHAR_USE_PCRE2 "Use PCRE2 for Unicode regex (recommended)" ON)
find_package(PCRE2 QUIET)
```

**Употреба:**
```cpp
#ifdef ZHAR_USE_PCRE2
#include <pcre2.h>

// Unicode regex с UCP и UTF флагове
pcre2_code *re = pcre2_compile(
    pattern, PCRE2_ZERO_TERMINATED,
    PCRE2_UTF | PCRE2_UCP,  // UTF-8 и Unicode properties
    &error_code, &error_offset, NULL
);
#endif
```

### ICU regex (алтернатива)

Ако PCRE2 не е наличен, може да се използва ICU regex.

**CMake конфигурация:**
```cmake
option(ZHAR_USE_ICU_REGEX "Use ICU regex instead of PCRE2" OFF)
```

**Употреба:**
```cpp
#ifdef ZHAR_USE_ICU_REGEX
#include <unicode/regex.h>

icu::RegexMatcher *matcher = new icu::RegexMatcher(pattern, 0, error);
matcher->reset(text);
#endif
```

## 5. Unicode утилити

### Нормализация до NFC

```cpp
#include "unicode_utils.h"

std::string keyword = "ако";
std::string normalized = zhar::unicode::normalize_to_nfc(keyword);
```

### Проверка на идентификатори

```cpp
bool valid = zhar::unicode::is_valid_identifier("български_идентификатор");
```

### Unicode категории

```cpp
char32_t codepoint = U'а';
bool is_letter = zhar::unicode::is_unicode_letter(codepoint);
bool is_alnum = zhar::unicode::is_unicode_alnum(codepoint);
```

## 6. Конфигурация на CMake

### Пълна конфигурация

```cmake
# C++20 стандарт
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# UTF-8 encoding
if(MSVC)
    add_compile_options(/utf-8)
else()
    add_compile_options(-finput-charset=UTF-8 -fexec-charset=UTF-8)
endif()

# Unicode библиотеки
option(ZHAR_USE_ICU ON)
option(ZHAR_USE_FMT ON)
option(ZHAR_USE_PCRE2 ON)

# Намери библиотеките
find_package(ICU REQUIRED COMPONENTS uc i18n)
find_package(PCRE2 QUIET)

# Link библиотеките
target_link_libraries(target PUBLIC ICU::uc ICU::i18n)
if(PCRE2_FOUND)
    target_link_libraries(target PUBLIC ${PCRE2_LIBRARIES})
endif()
```

### Минимална конфигурация (без ICU)

```cmake
# Само UTF-8 encoding
if(MSVC)
    add_compile_options(/utf-8)
else()
    add_compile_options(-finput-charset=UTF-8 -fexec-charset=UTF-8)
endif()

# {fmt} за форматиране
option(ZHAR_USE_FMT ON)
```

## 7. Компилиране

### С ICU4C и PCRE2

```bash
cd core/native/cpp
mkdir build && cd build

cmake .. \
    -DCMAKE_BUILD_TYPE=Release \
    -DZHAR_USE_ICU=ON \
    -DZHAR_USE_FMT=ON \
    -DZHAR_USE_PCRE2=ON \
    -DZHAR_V3=ON

cmake --build . -j$(nproc)
```

### Без ICU4C (с utfcpp fallback)

```bash
cmake .. \
    -DCMAKE_BUILD_TYPE=Release \
    -DZHAR_USE_ICU=OFF \
    -DZHAR_USE_UTFCPP=ON \
    -DZHAR_USE_FMT=ON

cmake --build . -j$(nproc)
```

## 8. Тестване

### Тест на NFC нормализация

```cpp
#include "unicode_utils.h"
#include <cassert>

void test_nfc_normalization() {
    std::string text = "ако";
    std::string normalized = zhar::unicode::normalize_to_nfc(text);
    assert(normalized == "ако");
}
```

### Тест на Unicode идентификатори

```cpp
void test_unicode_identifiers() {
    assert(zhar::unicode::is_valid_identifier("български"));
    assert(zhar::unicode::is_valid_identifier("идентификатор_123"));
    assert(!zhar::unicode::is_valid_identifier("123невалидно"));
}
```

## 9. Зависимости

### Задължителни
- C++20 компилатор (GCC 10+, Clang 10+, MSVC 2019+)
- CMake 3.15+

### Препоръчителни
- ICU4C (за Unicode нормализация)
- PCRE2 (за Unicode regex)
- {fmt} (за форматиране)

### Опционални
- utfcpp (fallback за UTF-8 обхождане)

## 10. Чеклист

### Преди компилиране
- [ ] C++20 компилатор инсталиран
- [ ] ICU4C инсталиран (препоръчително)
- [ ] PCRE2 инсталиран (препоръчително)
- [ ] CMake 3.15+ инсталиран

### При компилиране
- [ ] UTF-8 encoding опции са активирани
- [ ] C++20 стандарт е зададен
- [ ] Unicode библиотеките са линкнати
- [ ] Тестовете минават успешно

### При разработка
- [ ] Всички низове са в UTF-8
- [ ] Ключовите думи се нормализират до NFC
- [ ] Regex patterns използват Unicode флагове
- [ ] Форматирането използва {fmt}

## 11. Референции

- [ICU4C Documentation](https://unicode-org.github.io/icu/userguide/)
- [{fmt} Documentation](https://fmt.dev/)
- [PCRE2 Documentation](https://www.pcre.org/current/doc/html/)
- [Unicode Normalization Forms](https://unicode.org/reports/tr15/)
- [C++20 Standard](https://en.cppreference.com/w/cpp/20)

---

**Дата на имплементация:** 2025-01-10  
**Версия:** 1.0  
**Статус:** ✅ Имплементиран

