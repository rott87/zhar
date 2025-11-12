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

std::vector<Error> TypeChecker::typecheck(const frontend::ast::Program& program) {
    errors.clear();
    // TODO: Implement type checking logic
    return errors;
}

Type TypeChecker::check_expr(const frontend::ast::Expr& expr) {
    // TODO: Implement expression type checking
    return Type::unknown();
}

void TypeChecker::check_stmt(const frontend::ast::Stmt& stmt) {
    // TODO: Implement statement type checking
}

Type TypeChecker::check_binary(const frontend::ast::BinaryExpr& expr) {
    // TODO: Implement binary expression type checking
    return Type::unknown();
}

Type TypeChecker::check_unary(const frontend::ast::UnaryExpr& expr) {
    // TODO: Implement unary expression type checking
    return Type::unknown();
}

Type TypeChecker::check_call(const frontend::ast::CallExpr& expr) {
    // TODO: Implement function call type checking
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

