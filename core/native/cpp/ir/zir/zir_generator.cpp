/**
 * ЖАР C++ Core - ZIR Generator Implementation
 * 
 * Професионална имплементация на кодогенератор от AST към ZIR
 */

#include "zir_generator.h"
#include "../../frontend/ast/node.h"
#include <stdexcept>
#include <algorithm>

namespace zhar {
namespace ir {

ZirProgram ZirGenerator::generate(const frontend::ast::Program& program) {
    ZirProgram zir_program;
    
    for (const auto& stmt : program.statements) {
        generate_stmt(*stmt, zir_program.main_chunk);
    }
    
    // Add explicit halt at end
    zir_program.main_chunk.emit_opcode(ZirOp::HALT);
    return zir_program;
}

void ZirGenerator::generate_stmt(const frontend::ast::Stmt& stmt, Chunk& chunk) {
    using namespace frontend::ast;
    
    if (auto* let = dynamic_cast<const LetStmt*>(&stmt)) {
        // Evaluate expression and store in variable
        generate_expr(*let->value, chunk);
        uint32_t var_idx = chunk.add_name(let->name);
        chunk.emit_opcode_with_uint32(ZirOp::STORE_VAR, var_idx);
        
    } else if (auto* print = dynamic_cast<const PrintStmt*>(&stmt)) {
        // Evaluate expression and print
        generate_expr(*print->expr, chunk);
        chunk.emit_opcode(ZirOp::PRINT);
        
    } else if (auto* expr_stmt = dynamic_cast<const ExprStmt*>(&stmt)) {
        // Evaluate expression and discard result
        generate_expr(*expr_stmt->expr, chunk);
        // In a real implementation, we might need POP here
        
    } else if (auto* ret = dynamic_cast<const ReturnStmt*>(&stmt)) {
        if (ret->value) {
            generate_expr(*ret->value, chunk);
        } else {
            chunk.emit_opcode(ZirOp::PUSH_NULL);
        }
        chunk.emit_opcode(ZirOp::RETURN);
        
    } else if (auto* if_stmt = dynamic_cast<const IfStmt*>(&stmt)) {
        // Generate condition
        generate_expr(*if_stmt->condition, chunk);
        
        // Emit jump-if-false with placeholder offset
        size_t jump_if_false_pos = chunk.size();
        chunk.emit_opcode(ZirOp::JUMP_IF_FALSE);
        chunk.emit_byte(0); // Placeholder - will patch later
        chunk.emit_byte(0);
        chunk.emit_byte(0);
        chunk.emit_byte(0);
        
        // Generate then branch
        for (const auto& then_stmt : if_stmt->then_branch) {
            generate_stmt(*then_stmt, chunk);
        }
        
        // Handle else branch
        if (!if_stmt->else_branch.empty()) {
            // Jump over else branch
            size_t jump_over_else_pos = chunk.size();
            chunk.emit_opcode(ZirOp::JUMP);
            chunk.emit_byte(0); // Placeholder
            chunk.emit_byte(0);
            chunk.emit_byte(0);
            chunk.emit_byte(0);
            
            // Patch jump-if-false to point to else branch start
            size_t else_start = chunk.size();
            uint32_t else_offset = static_cast<uint32_t>(else_start);
            chunk.code[jump_if_false_pos + 1] = static_cast<uint8_t>(else_offset & 0xFF);
            chunk.code[jump_if_false_pos + 2] = static_cast<uint8_t>((else_offset >> 8) & 0xFF);
            chunk.code[jump_if_false_pos + 3] = static_cast<uint8_t>((else_offset >> 16) & 0xFF);
            chunk.code[jump_if_false_pos + 4] = static_cast<uint8_t>((else_offset >> 24) & 0xFF);
            
            // Generate else branch
            for (const auto& else_stmt : if_stmt->else_branch) {
                generate_stmt(*else_stmt, chunk);
            }
            
            // Patch jump-over-else to point to end
            size_t end_pos = chunk.size();
            uint32_t end_offset = static_cast<uint32_t>(end_pos);
            chunk.code[jump_over_else_pos + 1] = static_cast<uint8_t>(end_offset & 0xFF);
            chunk.code[jump_over_else_pos + 2] = static_cast<uint8_t>((end_offset >> 8) & 0xFF);
            chunk.code[jump_over_else_pos + 3] = static_cast<uint8_t>((end_offset >> 16) & 0xFF);
            chunk.code[jump_over_else_pos + 4] = static_cast<uint8_t>((end_offset >> 24) & 0xFF);
        } else {
            // Patch jump-if-false to point to end
            size_t end_pos = chunk.size();
            uint32_t end_offset = static_cast<uint32_t>(end_pos);
            chunk.code[jump_if_false_pos + 1] = static_cast<uint8_t>(end_offset & 0xFF);
            chunk.code[jump_if_false_pos + 2] = static_cast<uint8_t>((end_offset >> 8) & 0xFF);
            chunk.code[jump_if_false_pos + 3] = static_cast<uint8_t>((end_offset >> 16) & 0xFF);
            chunk.code[jump_if_false_pos + 4] = static_cast<uint8_t>((end_offset >> 24) & 0xFF);
        }
        
    } else if (auto* while_stmt = dynamic_cast<const WhileStmt*>(&stmt)) {
        // Loop start position
        size_t loop_start = chunk.size();
        
        // Generate condition
        generate_expr(*while_stmt->condition, chunk);
        
        // Emit jump-if-false to exit loop
        size_t jump_if_false_pos = chunk.size();
        chunk.emit_opcode(ZirOp::JUMP_IF_FALSE);
        chunk.emit_byte(0); // Placeholder
        chunk.emit_byte(0);
        chunk.emit_byte(0);
        chunk.emit_byte(0);
        
        // Generate loop body
        for (const auto& body_stmt : while_stmt->body) {
            generate_stmt(*body_stmt, chunk);
        }
        
        // Jump back to condition
        chunk.emit_opcode(ZirOp::JUMP);
        uint32_t loop_start_offset = static_cast<uint32_t>(loop_start);
        chunk.emit_byte(static_cast<uint8_t>(loop_start_offset & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((loop_start_offset >> 8) & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((loop_start_offset >> 16) & 0xFF));
        chunk.emit_byte(static_cast<uint8_t>((loop_start_offset >> 24) & 0xFF));
        
        // Patch jump-if-false to point to end
        size_t end_pos = chunk.size();
        uint32_t end_offset = static_cast<uint32_t>(end_pos);
        chunk.code[jump_if_false_pos + 1] = static_cast<uint8_t>(end_offset & 0xFF);
        chunk.code[jump_if_false_pos + 2] = static_cast<uint8_t>((end_offset >> 8) & 0xFF);
        chunk.code[jump_if_false_pos + 3] = static_cast<uint8_t>((end_offset >> 16) & 0xFF);
        chunk.code[jump_if_false_pos + 4] = static_cast<uint8_t>((end_offset >> 24) & 0xFF);
        
    } else if (auto* block = dynamic_cast<const BlockStmt*>(&stmt)) {
        // Generate all statements in block
        for (const auto& block_stmt : block->statements) {
            generate_stmt(*block_stmt, chunk);
        }
    }
    // TODO: Add support for for loops, function declarations, etc.
    // Планирани подобрения:
    // - For loops: генериране на loop body с правилни jump инструкции
    // - Function declarations: създаване на отделни chunks за функции
    // - Closures: capture на променливи от външен scope
    // - Recursive calls: поддръжка на рекурсивни извиквания
}

void ZirGenerator::generate_expr(const frontend::ast::Expr& expr, Chunk& chunk) {
    using namespace frontend::ast;
    
    if (auto* num = dynamic_cast<const NumberExpr*>(&expr)) {
        // Load number constant
        uint32_t const_idx = chunk.add_constant_number(num->value);
        chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, const_idx);
        
    } else if (auto* str = dynamic_cast<const StringExpr*>(&expr)) {
        // Load string constant
        uint32_t const_idx = chunk.add_constant_string(str->value);
        chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, const_idx);
        
    } else if (auto* bool_expr = dynamic_cast<const BooleanExpr*>(&expr)) {
        // Load boolean constant
        uint32_t const_idx = chunk.add_constant_boolean(bool_expr->value);
        chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, const_idx);
        
    } else if (auto* null_expr = dynamic_cast<const NullExpr*>(&expr)) {
        chunk.emit_opcode(ZirOp::PUSH_NULL);
        
    } else if (auto* ident = dynamic_cast<const IdentifierExpr*>(&expr)) {
        // Load variable
        uint32_t var_idx = chunk.add_name(ident->name);
        chunk.emit_opcode_with_uint32(ZirOp::LOAD_VAR, var_idx);
        
    } else if (auto* binary = dynamic_cast<const BinaryExpr*>(&expr)) {
        // Generate left and right operands
        generate_expr(*binary->left, chunk);
        generate_expr(*binary->right, chunk);
        
        // Emit appropriate operation
        if (binary->op == "+") {
            chunk.emit_opcode(ZirOp::ADD);
        } else if (binary->op == "-") {
            chunk.emit_opcode(ZirOp::SUB);
        } else if (binary->op == "*") {
            chunk.emit_opcode(ZirOp::MUL);
        } else if (binary->op == "/") {
            chunk.emit_opcode(ZirOp::DIV);
        } else if (binary->op == "%") {
            chunk.emit_opcode(ZirOp::MOD);
        } else if (binary->op == "==") {
            chunk.emit_opcode(ZirOp::EQ);
        } else if (binary->op == "!=") {
            chunk.emit_opcode(ZirOp::NE);
        } else if (binary->op == "<") {
            chunk.emit_opcode(ZirOp::LT);
        } else if (binary->op == "<=") {
            chunk.emit_opcode(ZirOp::LE);
        } else if (binary->op == ">") {
            chunk.emit_opcode(ZirOp::GT);
        } else if (binary->op == ">=") {
            chunk.emit_opcode(ZirOp::GE);
        } else if (binary->op == "&&" || binary->op == "и") {
            chunk.emit_opcode(ZirOp::AND);
        } else if (binary->op == "||" || binary->op == "или") {
            chunk.emit_opcode(ZirOp::OR);
        } else {
            throw std::runtime_error("Неподдържан бинарен оператор: " + binary->op);
        }
        
    } else if (auto* unary = dynamic_cast<const UnaryExpr*>(&expr)) {
        generate_expr(*unary->operand, chunk);
        
        if (unary->op == "-") {
            // Negate: push 0, then subtract
            uint32_t zero_idx = chunk.add_constant_number(0.0);
            chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, zero_idx);
            chunk.emit_opcode(ZirOp::SUB);
        } else if (unary->op == "!" || unary->op == "не") {
            chunk.emit_opcode(ZirOp::NOT);
        } else {
            throw std::runtime_error("Неподдържан унарен оператор: " + unary->op);
        }
        
    } else if (auto* assign = dynamic_cast<const AssignmentExpr*>(&expr)) {
        // Generate value
        generate_expr(*assign->value, chunk);
        // Store in variable
        uint32_t var_idx = chunk.add_name(assign->name);
        chunk.emit_opcode_with_uint32(ZirOp::STORE_VAR, var_idx);
        // Reload for expression value
        chunk.emit_opcode_with_uint32(ZirOp::LOAD_VAR, var_idx);
        
    } else if (auto* call = dynamic_cast<const CallExpr*>(&expr)) {
        // Generate arguments first (they go on stack in order)
        for (const auto& arg : call->args) {
            generate_expr(*arg, chunk);
        }
        
        // Generate callee (function name)
        // For builtin functions, callee should be an IdentifierExpr
        if (auto* ident = dynamic_cast<const IdentifierExpr*>(call->callee.get())) {
            // Push function name as string constant
            uint32_t func_name_idx = chunk.add_constant_string(ident->name);
            chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, func_name_idx);
        } else {
            // For other expressions, evaluate them
            generate_expr(*call->callee, chunk);
        }
        
        // Emit CALL opcode with argument count
        uint32_t arg_count = static_cast<uint32_t>(call->args.size());
        chunk.emit_opcode_with_uint32(ZirOp::CALL, arg_count);
        
    } else if (auto* list = dynamic_cast<const ListExpr*>(&expr)) {
        // TODO: Implement list literals
        // Планирана имплементация:
        // 1. Генериране на инструкции за създаване на списък
        // 2. Добавяне на елементи един по един
        // 3. Push на резултата на стека
        // Изисква: LIST_NEW, LIST_APPEND опкодове в ZIR
        throw std::runtime_error("Списъците още не са поддържани");
        
    } else if (auto* dict = dynamic_cast<const DictExpr*>(&expr)) {
        // TODO: Implement dict literals
        // Планирана имплементация:
        // 1. Генериране на инструкции за създаване на речник
        // 2. Добавяне на key-value двойки
        // 3. Push на резултата на стека
        // Изисква: DICT_NEW, DICT_SET опкодове в ZIR
        throw std::runtime_error("Речниците още не са поддържани");
        
    } else if (auto* index = dynamic_cast<const IndexExpr*>(&expr)) {
        // TODO: Implement indexing
        // Планирана имплементация:
        // 1. Генериране на container expression
        // 2. Генериране на index expression
        // 3. Емитиране на INDEX опкод
        // Изисква: INDEX опкод в ZIR и поддръжка в VM
        throw std::runtime_error("Индексирането още не е поддържано");
        
    } else if (auto* slice = dynamic_cast<const SliceExpr*>(&expr)) {
        // TODO: Implement slicing
        // Планирана имплементация:
        // 1. Генериране на container expression
        // 2. Генериране на start/end/step изрази
        // 3. Емитиране на SLICE опкод
        // Изисква: SLICE опкод в ZIR и поддръжка в VM
        throw std::runtime_error("Нарязването още не е поддържано");
    }
}

} // namespace ir
} // namespace zhar
