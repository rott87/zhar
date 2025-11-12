/**
 * Unicode утилити за ЖАР C++ Core - Имплементация
 */

#include "unicode_utils.h"

#ifdef ZHAR_USE_ICU
// ICU4C имплементация (препоръчително)
#include <unicode/unistr.h>
#include <unicode/normlzr.h>
#include <unicode/uchar.h>
#include <unicode/utf8.h>
#include <unicode/brkiter.h>
#include <unicode/coll.h>
#include <memory>
#include <algorithm>
#include <vector>

namespace zhar {
namespace unicode {

std::string normalize_to_nfc(std::string_view input) {
    if (input.empty()) {
        return std::string();
    }
    
    // Конвертирай UTF-8 string_view до ICU UnicodeString
    icu::UnicodeString ustr(input.data(), static_cast<int32_t>(input.length()), "UTF-8");
    
    // Нормализирай до NFC
    UErrorCode error = U_ZERO_ERROR;
    icu::UnicodeString normalized;
    icu::Normalizer::normalize(ustr, UNORM_NFC, 0, normalized, error);
    
    if (U_FAILURE(error)) {
        // При грешка, върни оригиналния низ
        return std::string(input);
    }
    
    // Конвертирай обратно до UTF-8
    std::string result;
    normalized.toUTF8String(result);
    return result;
}

bool is_unicode_letter(char32_t codepoint) {
    return u_isalpha(static_cast<UChar32>(codepoint)) != 0;
}

bool is_unicode_alnum(char32_t codepoint) {
    return u_isalnum(static_cast<UChar32>(codepoint)) != 0;
}

bool is_unicode_identifier_start(char32_t codepoint) {
    UChar32 uc = static_cast<UChar32>(codepoint);
    return u_isIDStart(uc) != 0 || uc == U'_';
}

bool is_unicode_identifier_continue(char32_t codepoint) {
    UChar32 uc = static_cast<UChar32>(codepoint);
    return u_isIDPart(uc) != 0;
}

std::string normalize_keyword(std::string_view keyword) {
    return normalize_to_nfc(keyword);
}

std::string ensure_utf8(std::string_view text) {
    // Проверка за валиден UTF-8
    icu::UnicodeString ustr(text.data(), static_cast<int32_t>(text.length()), "UTF-8");
    if (ustr.isBogus()) {
        // Невалиден UTF-8 - върни празен низ или обработка на грешка
        return std::string();
    }
    return std::string(text);
}

bool is_valid_identifier(std::string_view name) {
    if (name.empty()) {
        return false;
    }
    
    // Конвертирай до ICU UnicodeString
    icu::UnicodeString ustr(name.data(), static_cast<int32_t>(name.length()), "UTF-8");
    if (ustr.isBogus()) {
        return false;
    }
    
    // Проверка на първия символ
    UChar32 first = ustr.char32At(0);
    if (!is_unicode_identifier_start(first)) {
        return false;
    }
    
    // Проверка на останалите символи
    for (int32_t i = 1; i < ustr.length(); ) {
        UChar32 c = ustr.char32At(i);
        if (!is_unicode_identifier_continue(c)) {
            return false;
        }
        i += U16_LENGTH(c);
    }
    
    return true;
}

std::string case_fold(std::string_view text) {
    if (text.empty()) {
        return std::string();
    }
    
    // Конвертирай до ICU UnicodeString
    icu::UnicodeString ustr(text.data(), static_cast<int32_t>(text.length()), "UTF-8");
    if (ustr.isBogus()) {
        return std::string(text);
    }
    
    // Case-fold използвайки ICU
    // ICU76 foldCase приема само options като аргумент и връща референция
    icu::UnicodeString folded = ustr.foldCase(U_FOLD_CASE_DEFAULT);
    
    // Конвертирай обратно до UTF-8
    std::string result;
    folded.toUTF8String(result);
    return result;
}

bool case_fold_compare(std::string_view a, std::string_view b) {
    return case_fold(a) == case_fold(b);
}

std::vector<std::string> grapheme_clusters(std::string_view text) {
    if (text.empty()) {
        return {};
    }
    
    // Конвертирай до ICU UnicodeString
    icu::UnicodeString ustr(text.data(), static_cast<int32_t>(text.length()), "UTF-8");
    if (ustr.isBogus()) {
        return {std::string(text)};
    }
    
    std::vector<std::string> clusters;
    
    // Раздели на графемни клъстери използвайки ICU BreakIterator
    UErrorCode error = U_ZERO_ERROR;
    std::unique_ptr<icu::BreakIterator> bi(
        icu::BreakIterator::createCharacterInstance(icu::Locale::getDefault(), error));
    
    if (U_FAILURE(error) || !bi) {
        // Fallback: използвай простите Unicode символи
        clusters.push_back(std::string(text));
        return clusters;
    }
    
    bi->setText(ustr);
    int32_t start = bi->first();
    
    for (int32_t end = bi->next(); end != icu::BreakIterator::DONE; end = bi->next()) {
        icu::UnicodeString cluster = ustr.tempSubString(start, end - start);
        std::string cluster_utf8;
        cluster.toUTF8String(cluster_utf8);
        clusters.push_back(cluster_utf8);
        start = end;
    }
    
    return clusters;
}

size_t grapheme_length(std::string_view text) {
    return grapheme_clusters(text).size();
}

std::string grapheme_slice(std::string_view text, size_t start, size_t end) {
    auto clusters = grapheme_clusters(text);
    
    if (start >= clusters.size()) {
        return std::string();
    }
    
    if (end == std::string::npos || end > clusters.size()) {
        end = clusters.size();
    }
    
    std::string result;
    for (size_t i = start; i < end; ++i) {
        result += clusters[i];
    }
    
    return result;
}

std::vector<std::string> sort_bulgarian(std::vector<std::string> texts) {
    if (texts.empty()) {
        return texts;
    }
    
    // Използвай ICU Collator за българска подредба
    UErrorCode error = U_ZERO_ERROR;
    icu::Locale bg_locale("bg", "BG");
    std::unique_ptr<icu::Collator> collator(icu::Collator::createInstance(bg_locale, error));
    
    if (U_FAILURE(error) || !collator) {
        // Fallback: обикновено сортиране
        std::sort(texts.begin(), texts.end());
        return texts;
    }
    
    // Сортирай използвайки ICU колации
    std::sort(texts.begin(), texts.end(), [&collator](const std::string& a, const std::string& b) {
        icu::UnicodeString ustr_a(a.data(), static_cast<int32_t>(a.length()), "UTF-8");
        icu::UnicodeString ustr_b(b.data(), static_cast<int32_t>(b.length()), "UTF-8");
        // ICU Collator::compare връща EComparisonResult (LESS, EQUAL, GREATER)
        icu::Collator::EComparisonResult result = collator->compare(ustr_a, ustr_b);
        return result == icu::Collator::LESS;
    });
    
    return texts;
}

} // namespace unicode
} // namespace zhar

#elif defined(ZHAR_USE_UTFCPP)
// utfcpp имплементация (fallback)
// utfcpp header файлът се намира в source/utf8.h
#include "utf8.h"
#include <algorithm>
#include <cctype>
#include <vector>

namespace zhar {
namespace unicode {

std::string normalize_to_nfc(std::string_view input) {
    // utfcpp не поддържа нормализация директно
    // За сега върни оригиналния низ
    // За пълна NFC нормализация е необходим ICU
    return std::string(input);
}

bool is_unicode_letter(char32_t codepoint) {
    // Проста проверка - може да се подобри
    return (codepoint >= 0x0041 && codepoint <= 0x005A) || // A-Z
           (codepoint >= 0x0061 && codepoint <= 0x007A) || // a-z
           (codepoint >= 0x0400 && codepoint <= 0x04FF) || // Cyrillic
           (codepoint >= 0x0100 && codepoint <= 0x017F) || // Latin Extended-A
           (codepoint >= 0x0180 && codepoint <= 0x024F);   // Latin Extended-B
}

bool is_unicode_alnum(char32_t codepoint) {
    return is_unicode_letter(codepoint) ||
           (codepoint >= 0x0030 && codepoint <= 0x0039); // 0-9
}

bool is_unicode_identifier_start(char32_t codepoint) {
    return is_unicode_letter(codepoint) || codepoint == U'_';
}

bool is_unicode_identifier_continue(char32_t codepoint) {
    return is_unicode_alnum(codepoint) || codepoint == U'_';
}

std::string normalize_keyword(std::string_view keyword) {
    // Без ICU, не можем да правим пълна NFC нормализация
    return std::string(keyword);
}

std::string ensure_utf8(std::string_view text) {
    // Проверка за валиден UTF-8 с utfcpp
    if (!utf8::is_valid(text.begin(), text.end())) {
        return std::string();
    }
    return std::string(text);
}

bool is_valid_identifier(std::string_view name) {
    if (name.empty()) {
        return false;
    }
    
    // Проверка за валиден UTF-8
    if (!utf8::is_valid(name.begin(), name.end())) {
        return false;
    }
    
    // Проверка на първия символ
    auto it = name.begin();
    char32_t first = utf8::next(it, name.end());
    if (!is_unicode_identifier_start(first)) {
        return false;
    }
    
    // Проверка на останалите символи
    while (it != name.end()) {
        char32_t c = utf8::next(it, name.end());
        if (!is_unicode_identifier_continue(c)) {
            return false;
        }
    }
    
    return true;
}

// Fallback имплементации за utfcpp
std::string case_fold(std::string_view text) {
    // utfcpp не поддържа case-fold директно
    // Fallback: използвай проста tolower() (не е идеално)
    std::string result(text);
    std::transform(result.begin(), result.end(), result.begin(),
                   [](unsigned char c) { return std::tolower(c); });
    return result;
}

bool case_fold_compare(std::string_view a, std::string_view b) {
    return case_fold(a) == case_fold(b);
}

std::vector<std::string> grapheme_clusters(std::string_view text) {
    // utfcpp не поддържа графемни клъстери директно
    // Fallback: използвай простите Unicode символи
    std::vector<std::string> clusters;
    auto it = text.begin();
    while (it != text.end()) {
        auto next_it = it;
        utf8::next(next_it, text.end());
        clusters.emplace_back(it, next_it);
        it = next_it;
    }
    return clusters;
}

size_t grapheme_length(std::string_view text) {
    return grapheme_clusters(text).size();
}

std::string grapheme_slice(std::string_view text, size_t start, size_t end) {
    auto clusters = grapheme_clusters(text);
    if (start >= clusters.size()) {
        return std::string();
    }
    if (end == std::string::npos || end > clusters.size()) {
        end = clusters.size();
    }
    std::string result;
    for (size_t i = start; i < end; ++i) {
        result += clusters[i];
    }
    return result;
}

std::vector<std::string> sort_bulgarian(std::vector<std::string> texts) {
    // utfcpp не поддържа колации директно
    // Fallback: обикновено сортиране
    std::sort(texts.begin(), texts.end());
    return texts;
}

} // namespace unicode
} // namespace zhar

#else
// Минимална имплементация без Unicode библиотеки
#include <algorithm>
#include <cctype>

namespace zhar {
namespace unicode {

std::string normalize_to_nfc(std::string_view input) {
    // Без Unicode библиотека, не можем да правим нормализация
    return std::string(input);
}

bool is_unicode_letter(char32_t codepoint) {
    // Само ASCII букви
    return (codepoint >= 'A' && codepoint <= 'Z') ||
           (codepoint >= 'a' && codepoint <= 'z');
}

bool is_unicode_alnum(char32_t codepoint) {
    return is_unicode_letter(codepoint) ||
           (codepoint >= '0' && codepoint <= '9');
}

bool is_unicode_identifier_start(char32_t codepoint) {
    return is_unicode_letter(codepoint) || codepoint == '_';
}

bool is_unicode_identifier_continue(char32_t codepoint) {
    return is_unicode_alnum(codepoint) || codepoint == '_';
}

std::string normalize_keyword(std::string_view keyword) {
    return std::string(keyword);
}

std::string ensure_utf8(std::string_view text) {
    return std::string(text);
}

bool is_valid_identifier(std::string_view name) {
    if (name.empty()) {
        return false;
    }
    
    // Проста проверка - само ASCII
    if (!is_unicode_identifier_start(static_cast<char32_t>(name[0]))) {
        return false;
    }
    
    for (size_t i = 1; i < name.length(); ++i) {
        if (!is_unicode_identifier_continue(static_cast<char32_t>(name[i]))) {
            return false;
        }
    }
    
    return true;
}

// Минимални имплементации без Unicode библиотеки
std::string case_fold(std::string_view text) {
    // Минимална версия: използвай проста tolower() (само ASCII)
    std::string result(text);
    std::transform(result.begin(), result.end(), result.begin(),
                   [](unsigned char c) { return std::tolower(c); });
    return result;
}

bool case_fold_compare(std::string_view a, std::string_view b) {
    return case_fold(a) == case_fold(b);
}

std::vector<std::string> grapheme_clusters(std::string_view text) {
    // Минимална версия: всеки байт е отделен клъстер (не е правилно)
    std::vector<std::string> clusters;
    for (char c : text) {
        clusters.emplace_back(1, c);
    }
    return clusters;
}

size_t grapheme_length(std::string_view text) {
    return text.length();  // Минимална версия: дължина в байтове
}

std::string grapheme_slice(std::string_view text, size_t start, size_t end) {
    if (start >= text.length()) {
        return std::string();
    }
    if (end == std::string::npos || end > text.length()) {
        end = text.length();
    }
    return std::string(text.substr(start, end - start));
}

std::vector<std::string> sort_bulgarian(std::vector<std::string> texts) {
    // Минимална версия: обикновено сортиране
    std::sort(texts.begin(), texts.end());
    return texts;
}

} // namespace unicode
} // namespace zhar

#endif // ZHAR_USE_ICU / ZHAR_USE_UTFCPP

