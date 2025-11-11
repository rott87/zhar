/**
 * ЖАР C++ Core v3 - ZIR Generator
 * 
 * Генерира ZIR от AST
 */

#include "zhar/v3/zir_generator.h"
#include "../../frontend/ast/node.h"
#include "../../ir/zir/zir.h"
#include <stdexcept>

namespace zhar {
namespace v3 {

namespace ast = ::zhar::frontend::ast;

ZirGenerator::ZirGenerator() {
}

ir::ZirProgram ZirGenerator::generate(const ast::Program& program) {
    ir::ZirProgram zir_program;
    
    for (const auto& stmt : program.statements) {
        generate_stmt(*stmt, zir_program.main_chunk);
    }
    
    zir_program.main_chunk.emit_opcode(ir::ZirOp::HALT);
    return zir_program;
}

void ZirGenerator::generate_stmt(const ast::Stmt& stmt, ir::Chunk& chunk) {
    if (auto* let = dynamic_cast<const ast::LetStmt*>(&stmt)) {
        generate_expr(*let->value, chunk);
        uint32_t var_idx = chunk.add_name(let->name);
        chunk.emit_opcode(ir::ZirOp::STORE_VAR);
        chunk.emit_byte(static_cast<uint8_t>(var_idx & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((var_idx >> 8) & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((var_idx >> 16) & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((var_idx >> 24) & 0xFF));
    } else if (auto* print = dynamic_cast<const ast::PrintStmt*>(&stmt)) {
        generate_expr(*print->expr, chunk);
        chunk.emit_opcode(ir::ZirOp::PRINT);
    } else if (auto* expr_stmt = dynamic_cast<const ast::ExprStmt*>(&stmt)) {
        generate_expr(*expr_stmt->expr, chunk);
        // Pop result (ignore)
        // В реална имплементация би трябвало да има POP инструкция
    }
}

void ZirGenerator::generate_expr(const ast::Expr& expr, ir::Chunk& chunk) {
    if (auto* num = dynamic_cast<const ast::NumberExpr*>(&expr)) {
        uint32_t const_idx = chunk.add_constant_number(num->value);
        chunk.emit_opcode(ir::ZirOp::LOAD_CONST);
        // Emit constant index as uint32 (little-endian)
        chunk.emit_byte(static_cast<uint8_t>(const_idx & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((const_idx >> 8) & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((const_idx >> 16) & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((const_idx >> 24) & 0xFF));
    } else if (auto* ident = dynamic_cast<const ast::IdentifierExpr*>(&expr)) {
        uint32_t var_idx = chunk.add_name(ident->name);
        chunk.emit_opcode(ir::ZirOp::LOAD_VAR);
        chunk.emit_byte(static_cast<uint8_t>(var_idx & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((var_idx >> 8) & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((var_idx >> 16) & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((var_idx >> 24) & 0xFF));
    } else if (auto* binary = dynamic_cast<const ast::BinaryExpr*>(&expr)) {
        generate_expr(*binary->left, chunk);
        generate_expr(*binary->right, chunk);
        
        if (binary->op == "+") {
            chunk.emit_opcode(ir::ZirOp::ADD);
        } else if (binary->op == "-") {
            chunk.emit_opcode(ir::ZirOp::SUB);
        } else if (binary->op == "*") {
            chunk.emit_opcode(ir::ZirOp::MUL);
        } else if (binary->op == "/") {
            chunk.emit_opcode(ir::ZirOp::DIV);
        } else {
            throw std::runtime_error("Неподдържан оператор: " + binary->op);
        }
    }
}

} // namespace v3
} // namespace zhar

