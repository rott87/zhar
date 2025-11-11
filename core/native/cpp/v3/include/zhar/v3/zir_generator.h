/**
 * ЖАР C++ Core v3 - ZIR Generator Header
 */

#ifndef ZHAR_V3_ZIR_GENERATOR_H
#define ZHAR_V3_ZIR_GENERATOR_H

#include "../../frontend/ast/node.h"
#include "../../ir/zir/zir.h"

namespace zhar {
namespace v3 {

namespace ast = ::zhar::frontend::ast;

class ZirGenerator {
public:
    ZirGenerator();
    
    ir::ZirProgram generate(const ast::Program& program);
    
private:
    void generate_stmt(const ast::Stmt& stmt, ir::Chunk& chunk);
    void generate_expr(const ast::Expr& expr, ir::Chunk& chunk);
};

} // namespace v3
} // namespace zhar

#endif // ZHAR_V3_ZIR_GENERATOR_H

