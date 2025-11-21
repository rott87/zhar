/**
 * ЖАР C++ Core v2 - VM Utility Functions
 * 
 * Helper функции за работа с VM и Value
 */

#ifndef ZHAR_VM_UTILS_H
#define ZHAR_VM_UTILS_H

#include "vm.h"
#include <string>
#include <vector>
#include <sstream>

namespace zhar {
namespace backend {

/**
 * Utility функции за работа с VM
 */
namespace vm_utils {

/**
 * Форматира Value като string за debugging
 */
inline std::string value_to_string(const Value& value) {
    switch (value.type) {
        case Value::NUMBER:
            return std::to_string(value.as_number());
        case Value::STRING:
            return "\"" + value.as_string() + "\"";
        case Value::BOOLEAN:
            return value.as_boolean() ? "истина" : "лъжа";
        case Value::NULL_VAL:
        default:
            return "null";
    }
}

/**
 * Проверява дали Value е truthy
 */
inline bool is_truthy(const Value& value) {
    return value.is_truthy();
}

/**
 * Конвертира Value към number (с type coercion)
 */
inline double to_number(const Value& value) {
    switch (value.type) {
        case Value::NUMBER:
            return value.as_number();
        case Value::STRING: {
            try {
                return std::stod(value.as_string());
            } catch (...) {
                return 0.0;
            }
        }
        case Value::BOOLEAN:
            return value.as_boolean() ? 1.0 : 0.0;
        case Value::NULL_VAL:
        default:
            return 0.0;
    }
}

/**
 * Конвертира Value към string (с type coercion)
 */
inline std::string to_string(const Value& value) {
    return value.as_string();
}

/**
 * Конвертира Value към boolean (с type coercion)
 */
inline bool to_boolean(const Value& value) {
    return value.is_truthy();
}

/**
 * Сравнява две Value стойности
 */
inline bool equals(const Value& a, const Value& b) {
    if (a.type != b.type) {
        return false;
    }
    
    switch (a.type) {
        case Value::NUMBER:
            return a.as_number() == b.as_number();
        case Value::STRING:
            return a.as_string() == b.as_string();
        case Value::BOOLEAN:
            return a.as_boolean() == b.as_boolean();
        case Value::NULL_VAL:
        default:
            return true; // Both are null
    }
}

/**
 * Създава Value от number
 */
inline Value from_number(double n) {
    return Value(n);
}

/**
 * Създава Value от string
 */
inline Value from_string(const std::string& s) {
    return Value(s);
}

/**
 * Създава Value от boolean
 */
inline Value from_boolean(bool b) {
    return Value(b);
}

/**
 * Създава null Value
 */
inline Value null_value() {
    return Value();
}

/**
 * Проверява дали Value е null
 */
inline bool is_null(const Value& value) {
    return value.type == Value::NULL_VAL;
}

/**
 * Проверява дали Value е number
 */
inline bool is_number(const Value& value) {
    return value.type == Value::NUMBER;
}

/**
 * Проверява дали Value е string
 */
inline bool is_string(const Value& value) {
    return value.type == Value::STRING;
}

/**
 * Проверява дали Value е boolean
 */
inline bool is_boolean(const Value& value) {
    return value.type == Value::BOOLEAN;
}

} // namespace vm_utils

} // namespace backend
} // namespace zhar

#endif // ZHAR_VM_UTILS_H

