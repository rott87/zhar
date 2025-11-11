/**
 * ЖАР C++ Core v2 - Главен Header
 * 
 * Включва всички основни компоненти на компилатора
 */

#ifndef ZHAR_COMPILER_H
#define ZHAR_COMPILER_H

// Diagnostics
#include "diagnostics/error.h"

// Frontend
#include "frontend/lexer/token.h"
#include "frontend/parser/parser.h"
#include "frontend/ast/node.h"

// Semantics
#include "semantics/resolver/resolver.h"
#include "semantics/typecheck/typechecker.h"

// IR
#include "ir/zir/zir.h"

// Backend
#include "backend/vm/vm.h"

// FFI
#include "ffi/c_abi.h"
#include "ffi/cpp_api.h"

// Convenience namespace aliases
namespace zhar {
    namespace lexer = frontend;
    namespace parser = frontend;
    namespace ast = frontend::ast;
}

#endif // ZHAR_COMPILER_H


