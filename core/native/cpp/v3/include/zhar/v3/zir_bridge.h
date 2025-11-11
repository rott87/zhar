/**
 * ЖАР C++ Core v3 - ZIR Bridge Interface
 * 
 * Мост между AST Program и ZIR
 * Интерфейс/стъб с валидни типове за следващия етап
 */

#ifndef ZHAR_V3_ZIR_BRIDGE_H
#define ZHAR_V3_ZIR_BRIDGE_H

#include "../include/zhar/v3/frontend_api.h"
#include "../../../ir/zir/zir.h"
#include "../../../diagnostics/error.h"
#include <memory>

// Export symbols
#ifdef _WIN32
    #define ZHAR_V3_EXPORT __declspec(dllexport)
#else
    #define ZHAR_V3_EXPORT __attribute__((visibility("default")))
#endif

namespace zhar {
namespace v3 {

// Convert AST Program to ZIR
// This is a bridge interface - full implementation will come later
ZHAR_V3_EXPORT expected<ir::ZirProgram, Error> program_to_zir(
    const frontend::ast::Program& program
);

// Convenience: lex + parse + to_zir in one call
ZHAR_V3_EXPORT expected<ir::ZirProgram, Error> compile_to_zir(const std::string& source);

} // namespace v3
} // namespace zhar

#endif // ZHAR_V3_ZIR_BRIDGE_H

