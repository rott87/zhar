/**
 * ЖАР C++ Core v3 - Главен Header
 * 
 * Нова версия с пълна компилаторна архитектура
 * Namespace: zhar::v3
 */

#ifndef ZHAR_V3_COMPILER_H
#define ZHAR_V3_COMPILER_H

#include <string>
#include <vector>
#include "../../diagnostics/error.h"
#include "../../ir/zir/zir.h"

// Export symbols
#ifdef _WIN32
    #define ZHAR_V3_EXPORT __declspec(dllexport)
#else
    #define ZHAR_V3_EXPORT __attribute__((visibility("default")))
#endif

// Use variant for C++17 compatibility
#include <variant>
#include <stdexcept>

namespace zhar {
namespace v3 {
namespace detail {
    template<typename E>
    class unexpected {
        E err;
    public:
        unexpected(const E& e) : err(e) {}
        unexpected(E&& e) : err(std::move(e)) {}
        const E& error() const { return err; }
    };
    
    template<typename T, typename E>
    class expected {
        std::variant<T, E> data;
    public:
        expected(T&& t) : data(std::forward<T>(t)) {}
        expected(const T& t) : data(t) {}
        expected(E&& e) : data(std::forward<E>(e)) {}
        expected(const E& e) : data(e) {}
        expected(const unexpected<E>& u) : data(u.error()) {}
        expected(unexpected<E>&& u) : data(std::move(u.error())) {}
        bool has_value() const { return std::holds_alternative<T>(data); }
        T& value() { return std::get<T>(data); }
        const T& value() const { return std::get<T>(data); }
        E& error() { return std::get<E>(data); }
        const E& error() const { return std::get<E>(data); }
    };
}

template<typename T, typename E>
using expected = detail::expected<T, E>;

template<typename E>
using unexpected = detail::unexpected<E>;

// Main compiler class (v3)
class ZHAR_V3_EXPORT Compiler {
public:
    Compiler();
    
    // Compile source to ZIR
    expected<ir::ZirProgram, Error> compile(const std::string& source);
    
    // Get errors
    const std::vector<Error>& get_errors() const;
    
private:
    std::vector<Error> errors;
};

// Program execution (v3) - ще се имплементира по-късно
class Program {
public:
    explicit Program(ir::ZirProgram zir) : zir_program(std::move(zir)) {}
    
    expected<void, Error> execute();
    
    // Serialization
    std::vector<uint8_t> serialize_binary() const;
    bool serialize_to_file(const std::string& filepath) const;
    
    static expected<Program, Error> deserialize_binary(const std::vector<uint8_t>& data);
    static expected<Program, Error> deserialize_from_file(const std::string& filepath);
    
private:
    ir::ZirProgram zir_program;
};

// Convenience function
inline expected<ir::ZirProgram, Error> compile_to_zir(const std::string& source) {
    Compiler compiler;
    return compiler.compile(source);
}

} // namespace v3
} // namespace zhar

#endif // ZHAR_V3_COMPILER_H

