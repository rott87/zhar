/**
 * ЖАР C++ Core v2 - AST Node Implementations
 * 
 * Stub implementations за виртуални функции
 */

#include "node.h"
#include <sstream>

namespace zhar {
namespace frontend {
namespace ast {

std::string NumberExpr::to_string() const {
    return std::to_string(value);
}

std::string StringExpr::to_string() const {
    return "\"" + value + "\"";
}

std::string BooleanExpr::to_string() const {
    return value ? "истина" : "лъжа";
}

std::string IdentifierExpr::to_string() const {
    return name;
}

std::string BinaryExpr::to_string() const {
    return "(" + left->to_string() + " " + op + " " + right->to_string() + ")";
}

std::string UnaryExpr::to_string() const {
    return op + operand->to_string();
}

std::string CallExpr::to_string() const {
    std::ostringstream oss;
    oss << callee->to_string() << "(";
    for (size_t i = 0; i < args.size(); ++i) {
        if (i > 0) oss << ", ";
        oss << args[i]->to_string();
    }
    oss << ")";
    return oss.str();
}

std::string AssignmentExpr::to_string() const {
    return name + " = " + value->to_string();
}

std::string IndexExpr::to_string() const {
    return object->to_string() + "[" + index->to_string() + "]";
}

std::string SliceExpr::to_string() const {
    std::string s = object->to_string() + "[";
    if (start) s += start->to_string();
    s += ":";
    if (end) s += end->to_string();
    if (step) {
        s += ":";
        s += step->to_string();
    }
    s += "]";
    return s;
}

std::string AttributeAccessExpr::to_string() const {
    return object->to_string() + "." + attribute;
}

std::string ListExpr::to_string() const {
    std::ostringstream oss;
    oss << "[";
    for (size_t i = 0; i < elements.size(); ++i) {
        if (i > 0) oss << ", ";
        oss << elements[i]->to_string();
    }
    oss << "]";
    return oss.str();
}

std::string DictExpr::to_string() const {
    std::ostringstream oss;
    oss << "{";
    for (size_t i = 0; i < pairs.size(); ++i) {
        if (i > 0) oss << ", ";
        oss << pairs[i].first->to_string() << ": " << pairs[i].second->to_string();
    }
    oss << "}";
    return oss.str();
}

std::string NullExpr::to_string() const {
    return "нищо";
}

std::string ExprStmt::to_string() const {
    return expr->to_string() + ";";
}

std::string LetStmt::to_string() const {
    return "нека " + name + " = " + value->to_string() + ";";
}

std::string PrintStmt::to_string() const {
    return "печат " + expr->to_string() + ";";
}

std::string IfStmt::to_string() const {
    std::ostringstream oss;
    oss << "ако " << condition->to_string() << " {";
    for (const auto& stmt : then_branch) {
        oss << "\n  " << stmt->to_string();
    }
    oss << "\n}";
    if (!else_branch.empty()) {
        oss << " иначе {";
        for (const auto& stmt : else_branch) {
            oss << "\n  " << stmt->to_string();
        }
        oss << "\n}";
    }
    return oss.str();
}

std::string WhileStmt::to_string() const {
    std::ostringstream oss;
    oss << "докато " << condition->to_string() << " {";
    for (const auto& stmt : body) {
        oss << "\n  " << stmt->to_string();
    }
    oss << "\n}";
    return oss.str();
}

std::string ReturnStmt::to_string() const {
    if (value) {
        return "връщай " + value->to_string() + ";";
    }
    return "връщай;";
}

std::string FunctionStmt::to_string() const {
    std::ostringstream oss;
    oss << "функция " << name << "(";
    for (size_t i = 0; i < params.size(); ++i) {
        if (i > 0) oss << ", ";
        oss << params[i];
    }
    oss << ") {";
    for (const auto& stmt : body) {
        oss << "\n  " << stmt->to_string();
    }
    oss << "\n}";
    return oss.str();
}

std::string BlockStmt::to_string() const {
    std::ostringstream oss;
    oss << "{\n";
    for (const auto& stmt : statements) {
        oss << "  " << stmt->to_string() << "\n";
    }
    oss << "}";
    return oss.str();
}

std::string ForStmt::to_string() const {
    std::ostringstream oss;
    oss << "за " << variable << " в " << iterable->to_string() << " {\n";
    for (const auto& stmt : body) {
        oss << "  " << stmt->to_string() << "\n";
    }
    oss << "}";
    return oss.str();
}

std::string ConstStmt::to_string() const {
    return "константа " + name + " = " + value->to_string() + ";";
}

std::string ImportStmt::to_string() const {
    std::string s = "импортирай \"" + module + "\"";
    if (!alias.empty()) {
        s += " като " + alias;
    }
    return s + ";";
}

std::string Program::to_string() const {
    std::ostringstream oss;
    for (const auto& stmt : statements) {
        oss << stmt->to_string() << "\n";
    }
    return oss.str();
}

} // namespace ast
} // namespace frontend
} // namespace zhar


