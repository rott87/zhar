/**
 * ЖАР C++ Core - ZIR Generator
 * 
 * Генерира ZIR от AST
 */

#ifndef ZHAR_ZIR_GENERATOR_H
#define ZHAR_ZIR_GENERATOR_H

#include "zir.h"
#include "../../frontend/ast/node.h"

namespace zhar {
namespace ir {

class ZirGenerator {
public:
    ZirGenerator() = default;
    
    // Generate ZIR from AST Program
    ZirProgram generate(const frontend::ast::Program& program);
    
private:
    void generate_stmt(const frontend::ast::Stmt& stmt, Chunk& chunk);
    void generate_expr(const frontend::ast::Expr& expr, Chunk& chunk);
};

} // namespace ir
} // namespace zhar

#endif // ZHAR_ZIR_GENERATOR_H








