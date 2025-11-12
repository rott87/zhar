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
#include <memory>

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

// Forward declaration for FunctionType
class FunctionType;

// Type structure - използва std::unique_ptr<FunctionType> за функции
// Това решава recursive type проблема като използваме указател за function types
struct Type {
    TypeKind kind;
    std::unique_ptr<FunctionType> function_type;  // For FUNCTION kind, nullptr otherwise
    
    Type() : kind(TypeKind::UNKNOWN), function_type(nullptr) {}
    explicit Type(TypeKind k) : kind(k), function_type(nullptr) {}
    
    // Constructor for function types - дефиниран в implementation файла
    Type(const std::vector<Type>& params, const Type& return_type);
    
    // Copy constructor
    Type(const Type& other);
    
    // Copy assignment operator
    Type& operator=(const Type& other);
    
    // Move constructor
    Type(Type&& other) noexcept = default;
    
    // Move assignment operator
    Type& operator=(Type&& other) noexcept = default;
    
    ~Type() = default;
    
    bool operator==(const Type& other) const;
    std::string to_string() const;
    
    static Type number() { return Type(TypeKind::NUMBER); }
    static Type string() { return Type(TypeKind::STRING); }
    static Type boolean() { return Type(TypeKind::BOOLEAN); }
    static Type void_type() { return Type(TypeKind::VOID); }
    static Type unknown() { return Type(TypeKind::UNKNOWN); }
    static Type function(const std::vector<Type>& params, const Type& return_type);
};

// Function type structure - дефиниран след Type, за да може да използва Type по стойност
// Използваме std::unique_ptr<Type> за параметрите и return типа, за да избегнем infinite recursion
class FunctionType {
public:
    std::vector<std::unique_ptr<Type>> params;  // Parameter types
    std::unique_ptr<Type> return_type;          // Return type
    
    FunctionType() = default;
    
    // Constructor that takes Type values and converts them to unique_ptr
    FunctionType(const std::vector<Type>& p, const Type& ret);
    
    // Copy constructor
    FunctionType(const FunctionType& other);
    
    // Copy assignment operator
    FunctionType& operator=(const FunctionType& other);
    
    // Move constructor
    FunctionType(FunctionType&& other) noexcept = default;
    
    // Move assignment operator
    FunctionType& operator=(FunctionType&& other) noexcept = default;
    
    ~FunctionType() = default;
    
    bool operator==(const FunctionType& other) const;
};

class TypeChecker {
public:
    TypeChecker();
    
    std::vector<Error> typecheck(const frontend::ast::Program& program);
    
private:
    // Scope management: stack of scopes (each scope is a map of variable names to types)
    std::vector<std::unordered_map<std::string, Type>> scopes;
    std::unordered_map<std::string, Type> functions;  // Global function registry
    std::vector<Error> errors;
    
    // Scope management
    void begin_scope();
    void end_scope();
    void declare_variable(const std::string& name, const Type& type);
    void define_variable(const std::string& name, const Type& type);
    Type get_variable_type(const std::string& name) const;
    bool is_variable_defined(const std::string& name) const;
    
    Type check_expr(const frontend::ast::Expr& expr);
    void check_stmt(const frontend::ast::Stmt& stmt);
    
    Type check_binary(const frontend::ast::BinaryExpr& expr);
    Type check_unary(const frontend::ast::UnaryExpr& expr);
    Type check_call(const frontend::ast::CallExpr& expr);
    
    void error(const Span& span, const std::string& message);
    void error(const Span& span, ErrorCode code, const std::string& message);
};

} // namespace semantics
} // namespace zhar

#endif // ZHAR_TYPECHECKER_H


