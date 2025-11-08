#include "zhar_types.h"
#include "zhar_object.h"  // Include full definitions
#include <iostream>
#include <iomanip>
#include <sstream>

namespace zhar {

// Utility functions implementation
std::string type_name(const ZharValue& value) {
    return std::visit([](const auto& v) -> std::string {
        using T = std::decay_t<decltype(v)>;
        if constexpr (std::is_same_v<T, std::nullptr_t>) {
            return "нил";
        } else if constexpr (std::is_same_v<T, ZharBool>) {
            return "логика";
        } else if constexpr (std::is_same_v<T, ZharInt>) {
            return "цяло";
        } else if constexpr (std::is_same_v<T, ZharFloat>) {
            return "дробно";
        } else if constexpr (std::is_same_v<T, ZharString>) {
            return "низ";
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharList>>) {
            return "списък";
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharDict>>) {
            return "речник";
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharObject>>) {
            return "обект";
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharFunction>>) {
            return "функция";
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharClass>>) {
            return "клас";
        } else {
            return "неизвестен";
        }
    }, value);
}

ZharType get_type(const ZharValue& value) {
    return std::visit([](const auto& v) -> ZharType {
        using T = std::decay_t<decltype(v)>;
        if constexpr (std::is_same_v<T, std::nullptr_t>) {
            return ZharType::NIL;
        } else if constexpr (std::is_same_v<T, ZharBool>) {
            return ZharType::BOOL;
        } else if constexpr (std::is_same_v<T, ZharInt>) {
            return ZharType::INT;
        } else if constexpr (std::is_same_v<T, ZharFloat>) {
            return ZharType::FLOAT;
        } else if constexpr (std::is_same_v<T, ZharString>) {
            return ZharType::STRING;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharList>>) {
            return ZharType::LIST;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharDict>>) {
            return ZharType::DICT;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharObject>>) {
            return ZharType::OBJECT;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharFunction>>) {
            return ZharType::FUNCTION;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharClass>>) {
            return ZharType::CLASS;
        }
        return ZharType::NIL; // fallback
    }, value);
}

bool is_truthy(const ZharValue& value) {
    return std::visit([](const auto& v) -> bool {
        using T = std::decay_t<decltype(v)>;
        if constexpr (std::is_same_v<T, std::nullptr_t>) {
            return false;
        } else if constexpr (std::is_same_v<T, ZharBool>) {
            return v;
        } else if constexpr (std::is_same_v<T, ZharInt>) {
            return v != 0;
        } else if constexpr (std::is_same_v<T, ZharFloat>) {
            return v != 0.0;
        } else if constexpr (std::is_same_v<T, ZharString>) {
            return !v.empty();
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharList>>) {
            return v && !v->empty();
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharDict>>) {
            return v && !v->empty();
        } else {
            return v != nullptr; // objects, functions, classes are truthy if not null
        }
    }, value);
}

std::string to_string(const ZharValue& value) {
    return std::visit([](const auto& v) -> std::string {
        using T = std::decay_t<decltype(v)>;
        if constexpr (std::is_same_v<T, std::nullptr_t>) {
            return "нил";
        } else if constexpr (std::is_same_v<T, ZharBool>) {
            return v ? "истина" : "лъжа";
        } else if constexpr (std::is_same_v<T, ZharInt>) {
            return std::to_string(v);
        } else if constexpr (std::is_same_v<T, ZharFloat>) {
            std::ostringstream oss;
            oss << std::fixed << std::setprecision(6) << v;
            std::string str = oss.str();
            // Remove trailing zeros
            str.erase(str.find_last_not_of('0') + 1, std::string::npos);
            if (str.back() == '.') {
                str.pop_back();
            }
            return str;
        } else if constexpr (std::is_same_v<T, ZharString>) {
            return v;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharList>>) {
            if (!v) return "[]";
            std::string result = "[";
            for (size_t i = 0; i < v->size(); ++i) {
                if (i > 0) result += ", ";
                result += to_string((*v)[i]);
            }
            result += "]";
            return result;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharDict>>) {
            if (!v) return "{}";
            std::string result = "{";
            bool first = true;
            for (const auto& pair : *v) {
                if (!first) result += ", ";
                first = false;
                result += "\"" + pair.first + "\": " + to_string(pair.second);
            }
            result += "}";
            return result;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharObject>>) {
            return v ? v->to_string() : "<нил>";
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharFunction>>) {
            return v ? v->to_string() : "<нил>";
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharClass>>) {
            return v ? v->to_string() : "<нил>";
        } else {
            return "<неизвестен>";
        }
    }, value);
}

} // namespace zhar