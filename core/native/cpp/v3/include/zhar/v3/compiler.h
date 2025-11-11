/**
 * ЖАР C++ Core v3 - Главен Header
 * 
 * Нова версия с пълна компилаторна архитектура
 * Namespace: zhar::v3
 */

#ifndef ZHAR_V3_COMPILER_H
#define ZHAR_V3_COMPILER_H

// v3 namespace
namespace zhar {
namespace v3 {

// Re-export v2 components (за обратна съвместимост)
// Всички нови компоненти са в zhar::v3 namespace

// Forward declarations
namespace frontend {
    class Lexer;
    class Parser;
    namespace ast {
        class Program;
    }
}

namespace semantics {
    class Resolver;
    class TypeChecker;
}

namespace ir {
    class ZirProgram;
}

namespace backend {
    class VM;
}

// Main compiler class (v3)
class Compiler {
public:
    Compiler();
    ~Compiler();
    
    // Compile source to ZIR
    std::expected<ir::ZirProgram, Error> compile(const std::string& source);
    
    // Get errors
    const std::vector<Error>& get_errors() const;
    
private:
    std::vector<Error> errors;
};

// Program execution (v3)
class Program {
public:
    explicit Program(ir::ZirProgram zir);
    
    std::expected<void, Error> execute();
    
    // Serialization
    std::vector<uint8_t> serialize_binary() const;
    bool serialize_to_file(const std::string& filepath) const;
    
    static std::expected<Program, Error> deserialize_binary(const std::vector<uint8_t>& data);
    static std::expected<Program, Error> deserialize_from_file(const std::string& filepath);
    
private:
    ir::ZirProgram zir_program;
};

// Convenience function
std::expected<Program, Error> compile(const std::string& source);

} // namespace v3
} // namespace zhar

#endif // ZHAR_V3_COMPILER_H

