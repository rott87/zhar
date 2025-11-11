/**
 * ЖАР C++ Core v2 - Type Checker
 */

#ifndef ZHAR_TYPECHECKER_H
#define ZHAR_TYPECHECKER_H

#include "../../frontend/ast/node.h"
#include "../../diagnostics/error.h"
#include <string>
#include <unordered_map>
#include <vector>

namespace zhar {
namespace semantics {

// Type system
enum class TypeKind {
    NUMBER,
    STRING,
    BOOLEAN,
    FUNCTION,
    VOID,
    UNKNOWN
};

struct Type {
    TypeKind kind;
    std::vector<Type> params;  // For functions
    Type return_type;           // For functions
    
    Type() : kind(TypeKind::UNKNOWN) {}
    explicit Type(TypeKind k) : kind(k) {}
    
    bool operator==(const Type& other) const;
    std::string to_string() const;
    
    static Type number() { return Type(TypeKind::NUMBER); }
    static Type string() { return Type(TypeKind::STRING); }
    static Type boolean() { return Type(TypeKind::BOOLEAN); }
    static Type void_type() { return Type(TypeKind::VOID); }
    static Type unknown() { return Type(TypeKind::UNKNOWN); }
};

class TypeChecker {
public:
    TypeChecker();
    
    std::vector<Error> typecheck(const frontend::ast::Program& program);
    
private:
    std::unordered_map<std::string, Type> variables;
    std::unordered_map<std::string, Type> functions;
    std::vector<Error> errors;
    
    Type check_expr(const frontend::ast::Expr& expr);
    void check_stmt(const frontend::ast::Stmt& stmt);
    
    Type check_binary(const frontend::ast::BinaryExpr& expr);
    Type check_unary(const frontend::ast::UnaryExpr& expr);
    Type check_call(const frontend::ast::CallExpr& expr);
    
    void error(const Span& span, const std::string& message);
};

} // namespace semantics
} // namespace zhar

#endif // ZHAR_TYPECHECKER_H


