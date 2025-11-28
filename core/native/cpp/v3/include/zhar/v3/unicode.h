/**
 * ЖАР C++ Core v3 - Unicode Support (Cyrillic Core Hardening 3.0.2)
 * 
 * UTF-8 декодиране и XID идентификатор валидация за кирилица.
 * Следва UAX #31 за Unicode идентификатори.
 */

#ifndef ZHAR_V3_UNICODE_H
#define ZHAR_V3_UNICODE_H

#include <cstdint>
#include <string>
#include <string_view>
#include <vector>
#include <optional>

namespace zhar {
namespace v3 {
namespace unicode {

/**
 * UTF-8 декодиране - връща code point и брой консумирани байтове.
 * 
 * @param str Pointer към UTF-8 низ
 * @param len Дължина на низа
 * @return pair<code_point, bytes_consumed> или nullopt при грешка
 */
inline std::optional<std::pair<char32_t, size_t>> decode_utf8(const char* str, size_t len) {
    if (len == 0 || str == nullptr) {
        return std::nullopt;
    }
    
    uint8_t byte1 = static_cast<uint8_t>(str[0]);
    
    // ASCII (0x00 - 0x7F)
    if ((byte1 & 0x80) == 0) {
        return std::make_pair(static_cast<char32_t>(byte1), 1);
    }
    
    // 2-byte sequence (0xC0 - 0xDF)
    if ((byte1 & 0xE0) == 0xC0) {
        if (len < 2) return std::nullopt;
        uint8_t byte2 = static_cast<uint8_t>(str[1]);
        if ((byte2 & 0xC0) != 0x80) return std::nullopt;
        
        char32_t cp = ((byte1 & 0x1F) << 6) | (byte2 & 0x3F);
        if (cp < 0x80) return std::nullopt; // Overlong encoding
        return std::make_pair(cp, 2);
    }
    
    // 3-byte sequence (0xE0 - 0xEF)
    if ((byte1 & 0xF0) == 0xE0) {
        if (len < 3) return std::nullopt;
        uint8_t byte2 = static_cast<uint8_t>(str[1]);
        uint8_t byte3 = static_cast<uint8_t>(str[2]);
        if ((byte2 & 0xC0) != 0x80 || (byte3 & 0xC0) != 0x80) return std::nullopt;
        
        char32_t cp = ((byte1 & 0x0F) << 12) | ((byte2 & 0x3F) << 6) | (byte3 & 0x3F);
        if (cp < 0x800) return std::nullopt; // Overlong encoding
        if (cp >= 0xD800 && cp <= 0xDFFF) return std::nullopt; // Surrogates
        return std::make_pair(cp, 3);
    }
    
    // 4-byte sequence (0xF0 - 0xF7)
    if ((byte1 & 0xF8) == 0xF0) {
        if (len < 4) return std::nullopt;
        uint8_t byte2 = static_cast<uint8_t>(str[1]);
        uint8_t byte3 = static_cast<uint8_t>(str[2]);
        uint8_t byte4 = static_cast<uint8_t>(str[3]);
        if ((byte2 & 0xC0) != 0x80 || (byte3 & 0xC0) != 0x80 || (byte4 & 0xC0) != 0x80) {
            return std::nullopt;
        }
        
        char32_t cp = ((byte1 & 0x07) << 18) | ((byte2 & 0x3F) << 12) | 
                      ((byte3 & 0x3F) << 6) | (byte4 & 0x3F);
        if (cp < 0x10000 || cp > 0x10FFFF) return std::nullopt;
        return std::make_pair(cp, 4);
    }
    
    return std::nullopt;
}

/**
 * Итератор по code points в UTF-8 низ.
 */
class Utf8Iterator {
public:
    explicit Utf8Iterator(std::string_view str) 
        : data_(str.data()), len_(str.size()), pos_(0) {}
    
    bool has_next() const { return pos_ < len_; }
    
    std::optional<char32_t> next() {
        if (pos_ >= len_) return std::nullopt;
        
        auto result = decode_utf8(data_ + pos_, len_ - pos_);
        if (!result) {
            pos_++; // Skip invalid byte
            return std::nullopt;
        }
        
        pos_ += result->second;
        return result->first;
    }
    
    size_t position() const { return pos_; }
    
private:
    const char* data_;
    size_t len_;
    size_t pos_;
};

/**
 * Проверява дали code point е в Cyrillic блок.
 */
inline bool is_cyrillic(char32_t cp) {
    return (cp >= 0x0400 && cp <= 0x04FF) ||  // Cyrillic
           (cp >= 0x0500 && cp <= 0x052F) ||  // Cyrillic Supplement
           (cp >= 0x2DE0 && cp <= 0x2DFF) ||  // Cyrillic Extended-A
           (cp >= 0xA640 && cp <= 0xA69F) ||  // Cyrillic Extended-B
           (cp >= 0x1C80 && cp <= 0x1C8F);    // Cyrillic Extended-C
}

/**
 * Проверява дали code point е латинска буква.
 */
inline bool is_latin_letter(char32_t cp) {
    return (cp >= 'A' && cp <= 'Z') ||
           (cp >= 'a' && cp <= 'z') ||
           (cp >= 0x00C0 && cp <= 0x024F);  // Latin Extended
}

/**
 * Проверява дали code point е Unicode буква (Lu, Ll, Lt, Lm, Lo).
 * 
 * Опростена версия - покрива кирилица, латиница и основни Unicode букви.
 */
inline bool is_unicode_letter(char32_t cp) {
    // ASCII letters
    if ((cp >= 'A' && cp <= 'Z') || (cp >= 'a' && cp <= 'z')) {
        return true;
    }
    
    // Cyrillic (основни)
    if (cp >= 0x0410 && cp <= 0x044F) return true;  // А-я
    if (cp == 0x0401 || cp == 0x0451) return true;  // Ё, ё
    if (cp >= 0x0400 && cp <= 0x04FF) return true;  // Extended Cyrillic
    
    // Latin Extended
    if (cp >= 0x00C0 && cp <= 0x024F) return true;
    
    // Greek
    if (cp >= 0x0370 && cp <= 0x03FF) return true;
    
    // CJK
    if (cp >= 0x4E00 && cp <= 0x9FFF) return true;
    
    // Hiragana/Katakana
    if (cp >= 0x3040 && cp <= 0x30FF) return true;
    
    return false;
}

/**
 * Проверява дали code point е Unicode цифра (Nd).
 */
inline bool is_unicode_digit(char32_t cp) {
    // ASCII digits
    if (cp >= '0' && cp <= '9') return true;
    
    // Arabic-Indic digits
    if (cp >= 0x0660 && cp <= 0x0669) return true;
    
    // Extended Arabic-Indic
    if (cp >= 0x06F0 && cp <= 0x06F9) return true;
    
    return false;
}

/**
 * XID_Start - може да започва идентификатор (UAX #31).
 */
inline bool is_xid_start(char32_t cp) {
    if (cp == '_') return true;
    return is_unicode_letter(cp);
}

/**
 * XID_Continue - може да продължава идентификатор (UAX #31).
 */
inline bool is_xid_continue(char32_t cp) {
    if (cp == '_') return true;
    if (is_unicode_letter(cp)) return true;
    if (is_unicode_digit(cp)) return true;
    
    // Combining marks (Mn, Mc) - опростено
    if (cp >= 0x0300 && cp <= 0x036F) return true;  // Combining Diacritical Marks
    
    return false;
}

/**
 * Проверява дали низът е валиден идентификатор.
 */
inline bool is_valid_identifier(std::string_view str) {
    if (str.empty()) return false;
    
    Utf8Iterator iter(str);
    
    // Първият символ трябва да е XID_Start
    auto first = iter.next();
    if (!first || !is_xid_start(*first)) {
        return false;
    }
    
    // Останалите трябва да са XID_Continue
    while (iter.has_next()) {
        auto cp = iter.next();
        if (!cp || !is_xid_continue(*cp)) {
            return false;
        }
    }
    
    return true;
}

/**
 * Decode UTF-8 низ в вектор от code points.
 */
inline std::vector<char32_t> decode_string(std::string_view str) {
    std::vector<char32_t> result;
    Utf8Iterator iter(str);
    
    while (iter.has_next()) {
        auto cp = iter.next();
        if (cp) {
            result.push_back(*cp);
        }
    }
    
    return result;
}

/**
 * Script тип.
 */
enum class Script {
    Latin,
    Cyrillic,
    Common,
    Other
};

/**
 * Определя скрипта на code point.
 */
inline Script get_script(char32_t cp) {
    if (is_cyrillic(cp)) return Script::Cyrillic;
    if (is_latin_letter(cp)) return Script::Latin;
    if ((cp >= '0' && cp <= '9') || cp == '_') return Script::Common;
    return Script::Other;
}

/**
 * Проверява дали идентификаторът смесва скриптове.
 */
inline bool is_mixed_script(std::string_view str) {
    bool has_cyrillic = false;
    bool has_latin = false;
    
    Utf8Iterator iter(str);
    while (iter.has_next()) {
        auto cp = iter.next();
        if (!cp) continue;
        
        Script s = get_script(*cp);
        if (s == Script::Cyrillic) has_cyrillic = true;
        else if (s == Script::Latin) has_latin = true;
    }
    
    return has_cyrillic && has_latin;
}

} // namespace unicode
} // namespace v3
} // namespace zhar

#endif // ZHAR_V3_UNICODE_H

