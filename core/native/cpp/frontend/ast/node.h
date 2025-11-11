/**
 * ЖАР C++ Core v2 - AST Node Definitions
 */

#ifndef ZHAR_AST_NODE_H
#define ZHAR_AST_NODE_H

#include "../../diagnostics/error.h"
#include <memory>
#include <vector>
#include <string>

namespace zhar {
namespace frontend {
namespace ast {

// Forward declarations
class Node;
class Expr;
class Stmt;

// AST Node base class
class Node {
public:
    Span span;
    
    explicit Node(const Span& s) : span(s) {}
    virtual ~Node() = default;
    
    virtual std::string to_string() const = 0;
};

// Expression types
class Expr : public Node {
public:
    using Node::Node;
};

class NumberExpr : public Expr {
public:
    double value;
    NumberExpr(const Span& s, double v) : Expr(s), value(v) {}
    std::string to_string() const override;
};

class StringExpr : public Expr {
public:
    std::string value;
    StringExpr(const Span& s, const std::string& v) : Expr(s), value(v) {}
    std::string to_string() const override;
};

class BooleanExpr : public Expr {
public:
    bool value;
    BooleanExpr(const Span& s, bool v) : Expr(s), value(v) {}
    std::string to_string() const override;
};

class IdentifierExpr : public Expr {
public:
    std::string name;
    IdentifierExpr(const Span& s, const std::string& n) : Expr(s), name(n) {}
    std::string to_string() const override;
};

class BinaryExpr : public Expr {
public:
    std::unique_ptr<Expr> left;
    std::string op;
    std::unique_ptr<Expr> right;
    
    BinaryExpr(const Span& s, std::unique_ptr<Expr> l, const std::string& o, std::unique_ptr<Expr> r)
        : Expr(s), left(std::move(l)), op(o), right(std::move(r)) {}
    std::string to_string() const override;
};

class UnaryExpr : public Expr {
public:
    std::string op;
    std::unique_ptr<Expr> operand;
    
    UnaryExpr(const Span& s, const std::string& o, std::unique_ptr<Expr> op)
        : Expr(s), op(o), operand(std::move(op)) {}
    std::string to_string() const override;
};

class CallExpr : public Expr {
public:
    std::unique_ptr<Expr> callee;
    std::vector<std::unique_ptr<Expr>> args;
    
    CallExpr(const Span& s, std::unique_ptr<Expr> c, std::vector<std::unique_ptr<Expr>> a)
        : Expr(s), callee(std::move(c)), args(std::move(a)) {}
    std::string to_string() const override;
};

// Statement types
class Stmt : public Node {
public:
    using Node::Node;
};

class ExprStmt : public Stmt {
public:
    std::unique_ptr<Expr> expr;
    ExprStmt(const Span& s, std::unique_ptr<Expr> e) : Stmt(s), expr(std::move(e)) {}
    std::string to_string() const override;
};

class LetStmt : public Stmt {
public:
    std::string name;
    std::unique_ptr<Expr> value;
    
    LetStmt(const Span& s, const std::string& n, std::unique_ptr<Expr> v)
        : Stmt(s), name(n), value(std::move(v)) {}
    std::string to_string() const override;
};

class PrintStmt : public Stmt {
public:
    std::unique_ptr<Expr> expr;
    PrintStmt(const Span& s, std::unique_ptr<Expr> e) : Stmt(s), expr(std::move(e)) {}
    std::string to_string() const override;
};

class IfStmt : public Stmt {
public:
    std::unique_ptr<Expr> condition;
    std::vector<std::unique_ptr<Stmt>> then_branch;
    std::vector<std::unique_ptr<Stmt>> else_branch;
    
    IfStmt(const Span& s, std::unique_ptr<Expr> c, std::vector<std::unique_ptr<Stmt>> t,
           std::vector<std::unique_ptr<Stmt>> e = {})
        : Stmt(s), condition(std::move(c)), then_branch(std::move(t)), else_branch(std::move(e)) {}
    std::string to_string() const override;
};

class WhileStmt : public Stmt {
public:
    std::unique_ptr<Expr> condition;
    std::vector<std::unique_ptr<Stmt>> body;
    
    WhileStmt(const Span& s, std::unique_ptr<Expr> c, std::vector<std::unique_ptr<Stmt>> b)
        : Stmt(s), condition(std::move(c)), body(std::move(b)) {}
    std::string to_string() const override;
};

class ReturnStmt : public Stmt {
public:
    std::unique_ptr<Expr> value;
    ReturnStmt(const Span& s, std::unique_ptr<Expr> v) : Stmt(s), value(std::move(v)) {}
    std::string to_string() const override;
};

class FunctionStmt : public Stmt {
public:
    std::string name;
    std::vector<std::string> params;
    std::vector<std::unique_ptr<Stmt>> body;
    
    FunctionStmt(const Span& s, const std::string& n, std::vector<std::string> p,
                 std::vector<std::unique_ptr<Stmt>> b)
        : Stmt(s), name(n), params(std::move(p)), body(std::move(b)) {}
    std::string to_string() const override;
};

// Program
class Program {
public:
    std::vector<std::unique_ptr<Stmt>> statements;
    Span span;
    
    Program() : span(Span(1, 1, 1, 1, 0, 0)) {}
    std::string to_string() const;
};

} // namespace ast
} // namespace frontend
} // namespace zhar

#endif // ZHAR_AST_NODE_H

