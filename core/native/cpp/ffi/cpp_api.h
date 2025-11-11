/**
 * ЖАР C++ Core v2 - C++ API
 * 
 * Modern C++ API със std::expected за error handling
 */

#ifndef ZHAR_CPP_API_H
#define ZHAR_CPP_API_H

#include <expected>
#include <string>
#include <vector>
#include <memory>
#include "../diagnostics/error.h"
#include "../ir/zir/zir.h"
#include "../frontend/lexer/token.h"
#include "../frontend/ast/node.h"

namespace zhar {
namespace frontend {
    using Token = ::zhar::frontend::Token;
}

// Compiler class
class Compiler {
public:
    Compiler();
    ~Compiler();
    
    // Compile source code to ZIR
    std::expected<ir::ZirProgram, Error> compile(const std::string& source);
    
    // Get all errors from last compilation
    const std::vector<Error>& get_errors() const { return errors; }
    
private:
    std::vector<Error> errors;
    
    // Pipeline stages
    std::vector<::zhar::frontend::Token> tokenize(const std::string& source);
    std::unique_ptr<::zhar::frontend::ast::Program> parse(const std::vector<::zhar::frontend::Token>& tokens);
    void resolve(const frontend::ast::Program& program);
    void typecheck(const frontend::ast::Program& program);
    ir::ZirProgram generate_zir(const frontend::ast::Program& program);
};

// Program execution
class Program {
public:
    explicit Program(ir::ZirProgram zir);
    
    // Execute program
    std::expected<void, Error> execute();
    
    // Serialization (v3 ZIR format)
    std::vector<uint8_t> serialize_binary() const;
    std::string serialize_json() const;
    bool serialize_to_file(const std::string& filepath) const;
    
    static std::expected<Program, Error> deserialize_binary(const std::vector<uint8_t>& data);
    static std::expected<Program, Error> deserialize_json(const std::string& json);
    static std::expected<Program, Error> deserialize_from_file(const std::string& filepath);
    
    // Validation
    static bool validate_binary_format(const std::vector<uint8_t>& data);
    
private:
    ir::ZirProgram zir_program;
};

// Convenience function
inline std::expected<Program, Error> compile(const std::string& source) {
    Compiler compiler;
    auto zir_result = compiler.compile(source);
    if (!zir_result.has_value()) {
        return std::unexpected(zir_result.error());
    }
    return Program(zir_result.value());
}

} // namespace zhar

#endif // ZHAR_CPP_API_H

