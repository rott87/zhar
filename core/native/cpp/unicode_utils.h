/**
 * Unicode утилити за ЖАР C++ Core
 * 
 * Поддръжка за:
 * - UTF-8 кодиране/декодиране
 * - NFC нормализация
 * - Unicode-осведомени операции
 * 
 * Използва ICU4C (препоръчително) или utfcpp (fallback)
 */

#ifndef ZHAR_UNICODE_UTILS_H
#define ZHAR_UNICODE_UTILS_H

#include <string>
#include <string_view>
#include <vector>

namespace zhar {
namespace unicode {

/**
 * Нормализира текст до NFC форма (Canonical Composition).
 * 
 * NFC е стандартната форма за Unicode текст, която комбинира
 * комбиниращи се знаци с базовите им знаци.
 * 
 * @param input Входен текст (може да е в NFD, NFKC, NFKD форма)
 * @return Текст в NFC форма
 */
std::string normalize_to_nfc(std::string_view input);

/**
 * Проверява дали символът е Unicode буква.
 * 
 * Включва:
 * - Lu (Uppercase Letter)
 * - Ll (Lowercase Letter)
 * - Lt (Titlecase Letter)
 * - Lm (Modifier Letter)
 * - Lo (Other Letter)
 * - Nl (Letter Number)
 * 
 * @param codepoint Unicode кодова точка
 * @return True ако е буква, False иначе
 */
bool is_unicode_letter(char32_t codepoint);

/**
 * Проверява дали символът е Unicode буква или цифра.
 * 
 * @param codepoint Unicode кодова точка
 * @return True ако е буква или цифра, False иначе
 */
bool is_unicode_alnum(char32_t codepoint);

/**
 * Проверява дали символът може да започва идентификатор.
 * 
 * Включва букви и долна черта.
 * 
 * @param codepoint Unicode кодова точка
 * @return True ако може да започва идентификатор
 */
bool is_unicode_identifier_start(char32_t codepoint);

/**
 * Проверява дали символът може да продължава идентификатор.
 * 
 * Включва букви, цифри, долна черта и комбиниращи се знаци.
 * 
 * @param codepoint Unicode кодова точка
 * @return True ако може да продължава идентификатор
 */
bool is_unicode_identifier_continue(char32_t codepoint);

/**
 * Нормализира ключова дума до NFC форма.
 * 
 * Това е критично за правилното разпознаване на ключовите думи,
 * тъй като Unicode текст може да бъде представен в различни форми.
 * 
 * @param keyword Ключова дума (може да е в различна Unicode форма)
 * @return Ключова дума в NFC форма
 */
std::string normalize_keyword(std::string_view keyword);

/**
 * Конвертира UTF-8 низ до UTF-8 bytes.
 * 
 * @param text Unicode низ
 * @return UTF-8 bytes
 */
std::string ensure_utf8(std::string_view text);

/**
 * Проверява дали низът е валиден идентификатор.
 * 
 * @param name Низ за проверка
 * @return True ако е валиден идентификатор
 */
bool is_valid_identifier(std::string_view name);

/**
 * Case-fold текст за безопасно сравнение без регистър.
 * 
 * Case-fold е по-агресивно от tolower() и е предназначено за
 * сравнения без регистър. Винаги използвай case-fold за сравнения
 * на идентификатори, не tolower() или toupper().
 * 
 * @param text Текст за case-fold
 * @return Case-folded текст
 */
std::string case_fold(std::string_view text);

/**
 * Case-fold сравнение на два низа.
 * 
 * Винаги използвай case-fold за сравнения на идентификатори,
 * не tolower() или toupper().
 * 
 * @param a Първи низ
 * @param b Втори низ
 * @return True ако низовете са равни (case-insensitively)
 */
bool case_fold_compare(std::string_view a, std::string_view b);

/**
 * Разделя текст на графемни клъстери.
 * 
 * Графемните клъстери са визуални единици в Unicode,
 * които могат да съдържат множество кодови точки.
 * Използвай ги за курсор в IDE, рязане на низове и т.н.
 * 
 * @param text Текст за разделяне
 * @return Вектор от графемни клъстери
 */
std::vector<std::string> grapheme_clusters(std::string_view text);

/**
 * Връща дължината на текста в графемни клъстери.
 * 
 * @param text Текст за измерване
 * @return Брой графемни клъстери
 */
size_t grapheme_length(std::string_view text);

/**
 * Взима срез от текст по графемни клъстери.
 * 
 * @param text Текст за рязане
 * @param start Начален индекс (в графемни клъстери)
 * @param end Краен индекс (в графемни клъстери, опционално)
 * @return Срез от текста
 */
std::string grapheme_slice(std::string_view text, size_t start, size_t end = std::string::npos);

/**
 * Сортира вектор от низове по българска азбучна подредба.
 * 
 * Използва ICU колации за българска подредба.
 * 
 * @param texts Вектор от низове за сортиране
 * @return Сортиран вектор
 */
std::vector<std::string> sort_bulgarian(std::vector<std::string> texts);

} // namespace unicode
} // namespace zhar

#endif // ZHAR_UNICODE_UTILS_H

