/**
 * ЖАР C++ Core v3 - Compiler Implementation
 * 
 * compile_to_zir() функция
 */

#include "zhar/v3/compiler.h"
#include "zhar/v3/lexer.h"
#include "zhar/v3/parser.h"
#include "zhar/v3/zir_generator.h"
#include "../../diagnostics/error.h"
#include <expected>
#include <string>

namespace zhar {
namespace v3 {

Compiler::Compiler() {
}

expected<ir::ZirProgram, Error> Compiler::compile(const std::string& source) {
    errors.clear();
    
    // Lex
    frontend::Lexer lexer(source);
    auto tokens = lexer.tokenize();
    if (lexer.has_errors()) {
        errors = lexer.get_errors();
        if (!errors.empty()) {
            return unexpected<Error>(errors[0]);
        }
    }
    
    // Parse
    frontend::Parser parser(tokens);
    auto program = parser.parse();
    if (parser.has_errors()) {
        errors = parser.get_errors();
        if (!errors.empty()) {
            return unexpected<Error>(errors[0]);
        }
    }
    
    if (!program) {
        return unexpected<Error>(Error(
            ErrorCode::PARSE_INVALID_EXPRESSION,
            Span(1, 1, 1, 1, 0, 0),
            "Неуспешно парсиране"
        ));
    }
    
    // Generate ZIR
    ZirGenerator generator;
    try {
        // program is std::unique_ptr<zhar::frontend::ast::Program>
        auto zir = generator.generate(*program);
        return zir;
    } catch (const std::exception& e) {
        return unexpected<Error>(Error(
            ErrorCode::IR_SERIALIZATION_ERROR,
            Span(1, 1, 1, 1, 0, 0),
            std::string("Грешка при генериране на ZIR: ") + e.what()
        ));
    }
}

const std::vector<Error>& Compiler::get_errors() const {
    return errors;
}

} // namespace v3
} // namespace zhar

