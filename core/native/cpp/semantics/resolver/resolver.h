/**
 * ЖАР C++ Core v2 - Resolver (Name Resolution)
 */

#ifndef ZHAR_RESOLVER_H
#define ZHAR_RESOLVER_H

#include "../../frontend/ast/node.h"
#include "../../diagnostics/error.h"
#include <unordered_map>
#include <vector>
#include <string>

namespace zhar {
namespace semantics {

enum class ScopeType {
    GLOBAL,
    FUNCTION,
    BLOCK
};

struct Scope {
    ScopeType type;
    std::unordered_map<std::string, bool> variables;  // name -> is_defined
    
    Scope(ScopeType t) : type(t) {}
};

class Resolver {
public:
    Resolver();
    
    std::vector<Error> resolve(const frontend::ast::Program& program);
    
private:
    std::vector<Scope> scopes;
    std::vector<Error> errors;
    
    void begin_scope(ScopeType type);
    void end_scope();
    
    void declare(const std::string& name);
    void define(const std::string& name);
    
    void resolve(const frontend::ast::Stmt& stmt);
    void resolve(const frontend::ast::Expr& expr);
    
    void resolve_local(const frontend::ast::IdentifierExpr& expr, const std::string& name);
    
    bool is_in_scope(const std::string& name) const;
};

} // namespace semantics
} // namespace zhar

#endif // ZHAR_RESOLVER_H


