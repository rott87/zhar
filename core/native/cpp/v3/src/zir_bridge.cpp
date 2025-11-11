/**
 * ЖАР C++ Core v3 - ZIR Bridge Implementation (Stub)
 * 
 * Интерфейс/стъб с валидни типове за следващия етап
 */

#include "../include/zhar/v3/zir_bridge.h"
#include "../include/zhar/v3/zir_generator.h"
#include "../include/zhar/v3/frontend_api.h"

namespace zhar {
namespace v3 {

expected<ir::ZirProgram, Error> program_to_zir(const frontend::ast::Program& program) {
    try {
        // Use existing ZirGenerator
        ZirGenerator generator;
        auto zir = generator.generate(program);
        
        // ZirGenerator doesn't have error reporting yet, so we just return the result
        return zir;
    } catch (const std::exception& e) {
        Error error(
            ErrorCode::UNKNOWN_ERROR,
            Span{1, 1, 1, 1, 0, 0},
            std::string("ZIR generation exception: ") + e.what()
        );
        return unexpected<Error>(error);
    }
}

expected<ir::ZirProgram, Error> compile_to_zir(const std::string& source) {
    // Lex and parse
    auto parse_result = parse(source);
    if (!parse_result.has_value()) {
        return unexpected<Error>(parse_result.error());
    }
    
    // Convert to ZIR
    return program_to_zir(*parse_result.value());
}

} // namespace v3
} // namespace zhar

