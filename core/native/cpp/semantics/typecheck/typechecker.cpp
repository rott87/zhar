/**
 * ЖАР C++ Core v2 - Type Checker Implementation
 */

#include "typechecker.h"
#include <sstream>

namespace zhar {
namespace semantics {

// FunctionType implementation
FunctionType::FunctionType(const std::vector<Type>& p, const Type& ret) {
    params.reserve(p.size());
    for (const auto& param : p) {
        params.push_back(std::make_unique<Type>(param));
    }
    return_type = std::make_unique<Type>(ret);
}

FunctionType::FunctionType(const FunctionType& other) {
    params.reserve(other.params.size());
    for (const auto& param : other.params) {
        if (param) {
            params.push_back(std::make_unique<Type>(*param));
        }
    }
    if (other.return_type) {
        return_type = std::make_unique<Type>(*other.return_type);
    }
}

FunctionType& FunctionType::operator=(const FunctionType& other) {
    if (this != &other) {
        params.clear();
        params.reserve(other.params.size());
        for (const auto& param : other.params) {
            if (param) {
                params.push_back(std::make_unique<Type>(*param));
            }
        }
        if (other.return_type) {
            return_type = std::make_unique<Type>(*other.return_type);
        } else {
            return_type = nullptr;
        }
    }
    return *this;
}

bool FunctionType::operator==(const FunctionType& other) const {
    if (params.size() != other.params.size()) {
        return false;
    }
    for (size_t i = 0; i < params.size(); ++i) {
        if (!params[i] || !other.params[i]) {
            return false;
        }
        if (*params[i] != *other.params[i]) {
            return false;
        }
    }
    if (!return_type || !other.return_type) {
        return return_type == other.return_type;
    }
    return *return_type == *other.return_type;
}

// Type implementation
Type::Type(const std::vector<Type>& params, const Type& return_type)
    : kind(TypeKind::FUNCTION), 
      function_type(std::make_unique<FunctionType>(params, return_type)) {}

Type::Type(const Type& other) 
    : kind(other.kind), 
      function_type(other.function_type ? std::make_unique<FunctionType>(*other.function_type) : nullptr) {}

Type& Type::operator=(const Type& other) {
    if (this != &other) {
        kind = other.kind;
        function_type = other.function_type ? std::make_unique<FunctionType>(*other.function_type) : nullptr;
    }
    return *this;
}

Type Type::function(const std::vector<Type>& params, const Type& return_type) {
    return Type(params, return_type);
}

bool Type::operator==(const Type& other) const {
    if (kind != other.kind) {
        return false;
    }
    if (kind == TypeKind::FUNCTION) {
        if (!function_type || !other.function_type) {
            return function_type == other.function_type;
        }
        return *function_type == *other.function_type;
    }
    return true;
}

std::string Type::to_string() const {
    switch (kind) {
        case TypeKind::NUMBER:
            return "цяло";
        case TypeKind::STRING:
            return "низ";
        case TypeKind::BOOLEAN:
            return "булев";
        case TypeKind::FUNCTION:
            if (function_type) {
                std::ostringstream oss;
                oss << "функция(";
                for (size_t i = 0; i < function_type->params.size(); ++i) {
                    if (function_type->params[i]) {
                        oss << function_type->params[i]->to_string();
                    } else {
                        oss << "неизвестен";
                    }
                    if (i < function_type->params.size() - 1) {
                        oss << ", ";
                    }
                }
                oss << ") -> ";
                if (function_type->return_type) {
                    oss << function_type->return_type->to_string();
                } else {
                    oss << "неизвестен";
                }
                return oss.str();
            }
            return "функция";
        case TypeKind::VOID:
            return "празно";
        case TypeKind::UNKNOWN:
        default:
            return "неизвестен";
    }
}

// TypeChecker implementation
TypeChecker::TypeChecker() = default;

void TypeChecker::begin_scope() {
    scopes.emplace_back();
}

void TypeChecker::end_scope() {
    if (!scopes.empty()) {
        scopes.pop_back();
    }
}

void TypeChecker::declare_variable(const std::string& name, const Type& type) {
    if (scopes.empty()) {
        return;
    }
    // Check if variable is already declared in current scope
    auto& current_scope = scopes.back();
    if (current_scope.find(name) != current_scope.end()) {
        // Variable already declared in this scope (shadowing is allowed, but warn?)
        // For now, we allow shadowing
    }
    // Declare variable (not yet defined)
    current_scope[name] = Type::unknown();
}

void TypeChecker::define_variable(const std::string& name, const Type& type) {
    if (scopes.empty()) {
        return;
    }
    // Define variable in current scope
    auto& current_scope = scopes.back();
    current_scope[name] = type;
}

Type TypeChecker::get_variable_type(const std::string& name) const {
    // Search from innermost scope to outermost
    for (auto it = scopes.rbegin(); it != scopes.rend(); ++it) {
        const auto& scope = *it;
        auto found = scope.find(name);
        if (found != scope.end()) {
            return found->second;
        }
    }
    return Type::unknown();
}

bool TypeChecker::is_variable_defined(const std::string& name) const {
    // Search from innermost scope to outermost
    for (auto it = scopes.rbegin(); it != scopes.rend(); ++it) {
        const auto& scope = *it;
        if (scope.find(name) != scope.end()) {
            return true;
        }
    }
    return false;
}

std::vector<Error> TypeChecker::typecheck(const frontend::ast::Program& program) {
    errors.clear();
    scopes.clear();
    functions.clear();
    
    // Start with global scope
    begin_scope();
    
    // Check all statements
    for (const auto& stmt : program.statements) {
        check_stmt(*stmt);
    }
    
    // Clean up global scope
    end_scope();
    
    return errors;
}

Type TypeChecker::check_expr(const frontend::ast::Expr& expr) {
    // Handle different expression types using dynamic_cast
    if (auto* num = dynamic_cast<const frontend::ast::NumberExpr*>(&expr)) {
        return Type::number();
    }
    if (auto* str = dynamic_cast<const frontend::ast::StringExpr*>(&expr)) {
        return Type::string();
    }
    if (auto* bool_expr = dynamic_cast<const frontend::ast::BooleanExpr*>(&expr)) {
        return Type::boolean();
    }
    if (auto* ident = dynamic_cast<const frontend::ast::IdentifierExpr*>(&expr)) {
        // Check if variable is defined in any scope
        if (is_variable_defined(ident->name)) {
            return get_variable_type(ident->name);
        }
        // Variable not defined
        error(ident->span, ErrorCode::TYPE_UNDEFINED_VAR, "Недефинирана променлива: " + ident->name);
        return Type::unknown();
    }
    if (auto* bin = dynamic_cast<const frontend::ast::BinaryExpr*>(&expr)) {
        return check_binary(*bin);
    }
    if (auto* un = dynamic_cast<const frontend::ast::UnaryExpr*>(&expr)) {
        return check_unary(*un);
    }
    if (auto* call = dynamic_cast<const frontend::ast::CallExpr*>(&expr)) {
        return check_call(*call);
    }
    if (auto* list_expr = dynamic_cast<const frontend::ast::ListExpr*>(&expr)) {
        // List type - проверка за типове на елементите
        if (list_expr->elements.empty()) {
            // Празен списък - връщаме UNKNOWN (не можем да инференцираме типа)
            return Type::unknown();
        }
        
        // Проверяваме типа на първия елемент
        Type first_element_type = check_expr(*list_expr->elements[0]);
        
        // Проверяваме дали всички елементи имат същия тип
        for (size_t i = 1; i < list_expr->elements.size(); ++i) {
            Type element_type = check_expr(*list_expr->elements[i]);
            if (element_type != first_element_type && 
                element_type.kind != TypeKind::UNKNOWN && 
                first_element_type.kind != TypeKind::UNKNOWN) {
                // Различни типове в списъка - предупреждение
                error(list_expr->elements[i]->span, 
                      ErrorCode::TYPE_MISMATCH, 
                      "Елементите в списъка трябва да са от един и същ тип");
            }
        }
        
        // Връщаме типа на елементите (за сега без generic поддръжка в C++)
        // В бъдеще може да се добави GenericType структура
        return first_element_type;  // Връщаме типа на елементите като индикация
    }
    if (auto* dict_expr = dynamic_cast<const frontend::ast::DictExpr*>(&expr)) {
        // Dict type - проверка за типове на ключове и стойности
        if (dict_expr->entries.empty()) {
            // Празен речник - връщаме UNKNOWN
            return Type::unknown();
        }
        
        // Проверяваме типа на първия ключ и стойност
        Type first_key_type = check_expr(*dict_expr->entries[0].first);
        Type first_value_type = check_expr(*dict_expr->entries[0].second);
        
        // Проверяваме дали всички ключове и стойности имат същите типове
        for (size_t i = 1; i < dict_expr->entries.size(); ++i) {
            Type key_type = check_expr(*dict_expr->entries[i].first);
            Type value_type = check_expr(*dict_expr->entries[i].second);
            
            if (key_type != first_key_type && 
                key_type.kind != TypeKind::UNKNOWN && 
                first_key_type.kind != TypeKind::UNKNOWN) {
                error(dict_expr->entries[i].first->span,
                      ErrorCode::TYPE_MISMATCH,
                      "Ключовете в речника трябва да са от един и същ тип");
            }
            
            if (value_type != first_value_type && 
                value_type.kind != TypeKind::UNKNOWN && 
                first_value_type.kind != TypeKind::UNKNOWN) {
                error(dict_expr->entries[i].second->span,
                      ErrorCode::TYPE_MISMATCH,
                      "Стойностите в речника трябва да са от един и същ тип");
            }
        }
        
        // Връщаме типа на стойностите като индикация
        // В бъдеще може да се добави GenericType за речник<K, V>
        return first_value_type;
    }
    if (auto* null_expr = dynamic_cast<const frontend::ast::NullExpr*>(&expr)) {
        // Null type - for now, return UNKNOWN
        // Планирано за v2.3.0: имплементация на option types (Option<T>)
        // Това ще позволи по-добра type safety за nullable стойности
        return Type::unknown();
    }
    // Unknown expression type
    return Type::unknown();
}

void TypeChecker::check_stmt(const frontend::ast::Stmt& stmt) {
    // Handle different statement types using dynamic_cast
    if (auto* let = dynamic_cast<const frontend::ast::LetStmt*>(&stmt)) {
        // Declare variable first (before checking value, to allow self-reference in some cases)
        declare_variable(let->name, Type::unknown());
        // Check value expression
        Type value_type = check_expr(*let->value);
        // Define variable with its type
        define_variable(let->name, value_type);
    }
    else if (auto* expr_stmt = dynamic_cast<const frontend::ast::ExprStmt*>(&stmt)) {
        // Check expression
        check_expr(*expr_stmt->expr);
    }
    else if (auto* print = dynamic_cast<const frontend::ast::PrintStmt*>(&stmt)) {
        // Check expression (print accepts any type)
        check_expr(*print->expr);
    }
    else if (auto* if_stmt = dynamic_cast<const frontend::ast::IfStmt*>(&stmt)) {
        // Check condition (should be boolean)
        Type condition_type = check_expr(*if_stmt->condition);
        if (condition_type.kind != TypeKind::BOOLEAN && condition_type.kind != TypeKind::UNKNOWN) {
            error(if_stmt->condition->span, ErrorCode::TYPE_MISMATCH, "Условието в 'ако' трябва да е булев тип, получих: " + condition_type.to_string());
        }
        // Check then branch (new scope)
        begin_scope();
        for (const auto& then_stmt : if_stmt->then_branch) {
            check_stmt(*then_stmt);
        }
        end_scope();
        // Check else branch (new scope)
        begin_scope();
        for (const auto& else_stmt : if_stmt->else_branch) {
            check_stmt(*else_stmt);
        }
        end_scope();
    }
    else if (auto* while_stmt = dynamic_cast<const frontend::ast::WhileStmt*>(&stmt)) {
        // Check condition (should be boolean)
        Type condition_type = check_expr(*while_stmt->condition);
        if (condition_type.kind != TypeKind::BOOLEAN && condition_type.kind != TypeKind::UNKNOWN) {
            error(while_stmt->condition->span, ErrorCode::TYPE_MISMATCH, "Условието в 'докато' трябва да е булев тип, получих: " + condition_type.to_string());
        }
        // Check body (new scope for loop body)
        begin_scope();
        for (const auto& body_stmt : while_stmt->body) {
            check_stmt(*body_stmt);
        }
        end_scope();
    }
    else if (auto* for_stmt = dynamic_cast<const frontend::ast::ForStmt*>(&stmt)) {
        // Check iterable (should be list or dict - for now, accept any)
        Type iterable_type = check_expr(*for_stmt->iterable);
        // Планирано за v2.3.0: правилна проверка на iterable типове (list, dict, range)
        // Това ще позволи по-добра type safety и inference на loop променливите
        // Check body (new scope for loop body)
        begin_scope();
        // Declare loop variable in loop scope
        declare_variable(for_stmt->variable, Type::unknown());
        // Планирано за v2.3.0: inference на типа на loop променливата от iterable типа
        // Например: за list<int> -> променливата ще бъде int
        define_variable(for_stmt->variable, Type::unknown());
        // Check body
        for (const auto& body_stmt : for_stmt->body) {
            check_stmt(*body_stmt);
        }
        // End loop scope (removes loop variable)
        end_scope();
    }
    else if (auto* func = dynamic_cast<const frontend::ast::FunctionStmt*>(&stmt)) {
        // Store function signature (for now, unknown return type)
        // Планирано за v2.3.0: пълна type checking на функции с параметри и return type
        // Това ще позволи по-добра type safety и inference
        std::vector<Type> param_types;
        for (const auto& param : func->params) {
            // Планирано за v2.3.0: поддръжка на type annotations за параметри
            // Пример: функция име(параметър: int) -> int
            param_types.push_back(Type::unknown());
        }
        Type func_type = Type::function(param_types, Type::unknown());
        functions[func->name] = func_type;
        
        // Check function body (new scope for function parameters and body)
        begin_scope();
        // Declare parameters in function scope
        for (const auto& param : func->params) {
            declare_variable(param, Type::unknown());
            // Планирано за v2.3.0: използване на реални type annotations за параметри
            define_variable(param, Type::unknown());
        }
        // Check body
        for (const auto& body_stmt : func->body) {
            check_stmt(*body_stmt);
        }
        // End function scope (removes parameters)
        end_scope();
    }
    else if (auto* ret = dynamic_cast<const frontend::ast::ReturnStmt*>(&stmt)) {
        // Check return value (for now, accept any type)
        // Планирано за v2.3.0: проверка на return type спрямо декларирания тип на функцията
        // Това ще позволи по-добра type safety и предупреждения за несъответствие
        if (ret->value) {
            check_expr(*ret->value);
        }
    }
    else if (auto* const_stmt = dynamic_cast<const frontend::ast::ConstStmt*>(&stmt)) {
        // Declare constant first
        declare_variable(const_stmt->name, Type::unknown());
        // Check value expression
        Type value_type = check_expr(*const_stmt->value);
        // Define constant with its type
        define_variable(const_stmt->name, value_type);
    }
    else if (auto* import = dynamic_cast<const frontend::ast::ImportStmt*>(&stmt)) {
        // Import statements don't need type checking
        // Планирано за v2.3.0: type checking на импортирани модули
        // Ще включва: проверка на съществуващите модули, type resolution, и circular dependency detection
    }
    else if (auto* block = dynamic_cast<const frontend::ast::BlockStmt*>(&stmt)) {
        // Check all statements in block (new scope for block)
        begin_scope();
        for (const auto& block_stmt : block->statements) {
            check_stmt(*block_stmt);
        }
        end_scope();
    }
}

Type TypeChecker::check_binary(const frontend::ast::BinaryExpr& expr) {
    Type left_type = check_expr(*expr.left);
    Type right_type = check_expr(*expr.right);
    
    // Check for type mismatches
    if (left_type.kind == TypeKind::UNKNOWN || right_type.kind == TypeKind::UNKNOWN) {
        return Type::unknown();
    }
    
    // Arithmetic operators (+, -, *, /, %)
    if (expr.op == "+" || expr.op == "-" || expr.op == "*" || expr.op == "/" || expr.op == "%") {
        if (left_type.kind == TypeKind::NUMBER && right_type.kind == TypeKind::NUMBER) {
            return Type::number();
        }
        // String concatenation
        if (expr.op == "+" && left_type.kind == TypeKind::STRING && right_type.kind == TypeKind::STRING) {
            return Type::string();
        }
        // Type mismatch
        error(expr.span, ErrorCode::TYPE_MISMATCH, "Несъвместими типове за оператор '" + expr.op + "': " + left_type.to_string() + " vs " + right_type.to_string());
        return Type::unknown();
    }
    
    // Comparison operators (==, !=, <, >, <=, >=)
    if (expr.op == "==" || expr.op == "!=" || expr.op == "<" || expr.op == ">" || expr.op == "<=" || expr.op == ">=") {
        if (left_type.kind == right_type.kind) {
            return Type::boolean();
        }
        // Type mismatch
        error(expr.span, ErrorCode::TYPE_MISMATCH, "Несъвместими типове за оператор '" + expr.op + "': " + left_type.to_string() + " vs " + right_type.to_string());
        return Type::unknown();
    }
    
    // Logical operators (&&, ||)
    if (expr.op == "&&" || expr.op == "||") {
        if (left_type.kind == TypeKind::BOOLEAN && right_type.kind == TypeKind::BOOLEAN) {
            return Type::boolean();
        }
        // Type mismatch
        error(expr.span, ErrorCode::TYPE_MISMATCH, "Несъвместими типове за оператор '" + expr.op + "': " + left_type.to_string() + " vs " + right_type.to_string());
        return Type::unknown();
    }
    
    // Unknown operator
    return Type::unknown();
}

Type TypeChecker::check_unary(const frontend::ast::UnaryExpr& expr) {
    Type operand_type = check_expr(*expr.operand);
    
    if (operand_type.kind == TypeKind::UNKNOWN) {
        return Type::unknown();
    }
    
    // Logical NOT (!)
    if (expr.op == "!" || expr.op == "не") {
        if (operand_type.kind == TypeKind::BOOLEAN) {
            return Type::boolean();
        }
        error(expr.span, ErrorCode::TYPE_MISMATCH, "Несъвместим тип за оператор '" + expr.op + "': " + operand_type.to_string());
        return Type::unknown();
    }
    
    // Unary minus (-)
    if (expr.op == "-") {
        if (operand_type.kind == TypeKind::NUMBER) {
            return Type::number();
        }
        error(expr.span, ErrorCode::TYPE_MISMATCH, "Несъвместим тип за оператор '" + expr.op + "': " + operand_type.to_string());
        return Type::unknown();
    }
    
    // Unknown operator
    return Type::unknown();
}

Type TypeChecker::check_call(const frontend::ast::CallExpr& expr) {
    // Check if callee is an identifier
    if (auto* ident = dynamic_cast<const frontend::ast::IdentifierExpr*>(expr.callee.get())) {
        // Check if function is defined
        auto it = functions.find(ident->name);
        if (it != functions.end()) {
            // Function is defined - check arguments
            // Текущо: базова проверка на броя аргументи и типове
            // Планирано за v2.3.0: по-подробна проверка с type coercion и variadic arguments
            Type func_type = it->second;
            if (func_type.kind == TypeKind::FUNCTION && func_type.function_type) {
                // Check argument count
                size_t expected_args = func_type.function_type->params.size();
                size_t actual_args = expr.args.size();
                if (expected_args != actual_args) {
                    error(expr.span, ErrorCode::TYPE_MISMATCH, "Несъответствие в броя аргументи: очаквах " + std::to_string(expected_args) + ", получих " + std::to_string(actual_args));
                    return Type::unknown();
                }
                // Check argument types
                for (size_t i = 0; i < actual_args; ++i) {
                    Type arg_type = check_expr(*expr.args[i]);
                    if (func_type.function_type->params[i]) {
                        Type expected_type = *func_type.function_type->params[i];
                        if (arg_type.kind != expected_type.kind && arg_type.kind != TypeKind::UNKNOWN) {
                            error(expr.args[i]->span, ErrorCode::TYPE_MISMATCH, "Несъответствие в типа на аргумент " + std::to_string(i + 1) + ": очаквах " + expected_type.to_string() + ", получих " + arg_type.to_string());
                        }
                    }
                }
                // Return function return type
                if (func_type.function_type->return_type) {
                    return *func_type.function_type->return_type;
                }
                return Type::unknown();
            }
        }
        // Built-in functions
        if (ident->name == "печат" || ident->name == "print" || ident->name == "Печат") {
            // Print accepts any type
            if (!expr.args.empty()) {
                check_expr(*expr.args[0]);
            }
            return Type::void_type();
        }
        // Unknown function
        error(expr.span, ErrorCode::TYPE_NOT_CALLABLE, "Недефинирана функция: " + ident->name);
        return Type::unknown();
    }
    // Callee is not an identifier (e.g., method call, function expression)
    // Планирано за v2.3.0: type checking на method calls и function expressions
    // Ще включва: проверка на object типове, method resolution, и type inference
    check_expr(*expr.callee);
    return Type::unknown();
}

void TypeChecker::error(const Span& span, const std::string& message) {
    error(span, ErrorCode::TYPE_UNKNOWN, message);
}

void TypeChecker::error(const Span& span, ErrorCode code, const std::string& message) {
    errors.push_back(Error(code, span, message));
}

} // namespace semantics
} // namespace zhar

