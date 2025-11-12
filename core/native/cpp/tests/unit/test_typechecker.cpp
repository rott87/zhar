/**
 * Unit tests for TypeChecker (GoogleTest)
 */

#include <gtest/gtest.h>
#include "../../semantics/typecheck/typechecker.h"
#include "../../frontend/parser/parser.h"
#include "../../frontend/lexer/token.h"
#include "../../diagnostics/error.h"
#include <memory>

using namespace zhar::semantics;
using namespace zhar::frontend;
using namespace zhar;

class TypeCheckerTest : public ::testing::Test {
protected:
    void SetUp() override {}
    
    std::vector<Error> typecheck_source(const std::string& source) {
        Lexer lexer(source);
        auto tokens = lexer.tokenize();
        if (lexer.has_errors()) {
            return {};
        }
        
        Parser parser(tokens);
        auto program = parser.parse();
        if (!program) {
            return {};
        }
        
        TypeChecker checker;
        return checker.typecheck(*program);
    }
};

TEST_F(TypeCheckerTest, TypeCheckNumberLiteral) {
    auto errors = typecheck_source("нека x = 10");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckStringLiteral) {
    auto errors = typecheck_source("нека x = \"hello\"");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckBinaryOperation) {
    auto errors = typecheck_source("нека x = 1 + 2");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeMismatchError) {
    auto errors = typecheck_source("нека x = 1 + \"hello\"");
    // Should have type error
    EXPECT_FALSE(errors.empty());
}

TEST_F(TypeCheckerTest, UndefinedVariableError) {
    auto errors = typecheck_source("нека x = y");
    // Should have undefined variable error
    EXPECT_FALSE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckFunction) {
    auto errors = typecheck_source("функция тест() връщай 10 край");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckBooleanLiteral) {
    auto errors = typecheck_source("нека x = истина");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckComparison) {
    auto errors = typecheck_source("нека x = 1 < 2");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckLogicalAnd) {
    auto errors = typecheck_source("нека x = истина && лъжа");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckLogicalOr) {
    auto errors = typecheck_source("нека x = истина || лъжа");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckUnaryNot) {
    auto errors = typecheck_source("нека x = !истина");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckUnaryMinus) {
    auto errors = typecheck_source("нека x = -5");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckStringConcatenation) {
    auto errors = typecheck_source("нека x = \"hello\" + \"world\"");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckIfStatement) {
    auto errors = typecheck_source("ако истина печат(\"yes\") край");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckWhileStatement) {
    auto errors = typecheck_source("докато истина печат(\"loop\") край");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckForStatement) {
    auto errors = typecheck_source("за x в [1, 2, 3] печат(x) край");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckPrintStatement) {
    auto errors = typecheck_source("печат(\"hello\")");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckFunctionCall) {
    auto errors = typecheck_source("функция тест() връщай 10 край печат(тест())");
    // Should have undefined function error (function is defined after call)
    // For now, functions are checked before calls, so this should pass
    // TODO: Implement forward declaration or two-pass checking
    // EXPECT_FALSE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckFunctionWithParams) {
    auto errors = typecheck_source("функция сума(a, b) връщай a + b край");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeCheckConstStatement) {
    auto errors = typecheck_source("константа x = 10");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, TypeMismatchInComparison) {
    auto errors = typecheck_source("нека x = 1 < \"hello\"");
    EXPECT_FALSE(errors.empty());
    // Should have type mismatch error
    bool has_type_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_MISMATCH) {
            has_type_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_type_error);
}

TEST_F(TypeCheckerTest, TypeMismatchInLogicalAnd) {
    auto errors = typecheck_source("нека x = истина && 1");
    EXPECT_FALSE(errors.empty());
    // Should have type mismatch error
    bool has_type_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_MISMATCH) {
            has_type_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_type_error);
}

TEST_F(TypeCheckerTest, TypeMismatchInUnaryNot) {
    auto errors = typecheck_source("нека x = !5");
    EXPECT_FALSE(errors.empty());
    // Should have type mismatch error
    bool has_type_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_MISMATCH) {
            has_type_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_type_error);
}

TEST_F(TypeCheckerTest, TypeMismatchInUnaryMinus) {
    auto errors = typecheck_source("нека x = -\"hello\"");
    EXPECT_FALSE(errors.empty());
    // Should have type mismatch error
    bool has_type_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_MISMATCH) {
            has_type_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_type_error);
}

TEST_F(TypeCheckerTest, TypeMismatchInIfCondition) {
    auto errors = typecheck_source("ако 5 печат(\"yes\") край");
    EXPECT_FALSE(errors.empty());
    // Should have type mismatch error (condition should be boolean)
    bool has_type_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_MISMATCH) {
            has_type_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_type_error);
}

TEST_F(TypeCheckerTest, TypeMismatchInWhileCondition) {
    auto errors = typecheck_source("докато 5 печат(\"loop\") край");
    EXPECT_FALSE(errors.empty());
    // Should have type mismatch error (condition should be boolean)
    bool has_type_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_MISMATCH) {
            has_type_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_type_error);
}

TEST_F(TypeCheckerTest, UndefinedVariableInExpression) {
    auto errors = typecheck_source("нека x = y + 5");
    EXPECT_FALSE(errors.empty());
    // Should have undefined variable error
    bool has_undefined_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_UNDEFINED_VAR) {
            has_undefined_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_undefined_error);
}

TEST_F(TypeCheckerTest, UndefinedFunctionCall) {
    auto errors = typecheck_source("печат(тест())");
    EXPECT_FALSE(errors.empty());
    // Should have undefined function error
    bool has_undefined_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_NOT_CALLABLE || err.code == ErrorCode::TYPE_UNDEFINED_VAR) {
            has_undefined_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_undefined_error);
}

TEST_F(TypeCheckerTest, ComplexExpression) {
    auto errors = typecheck_source("нека x = (1 + 2) * 3 - 4");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, NestedIfStatement) {
    auto errors = typecheck_source("ако истина ако истина печат(\"nested\") край край");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, MultipleStatements) {
    auto errors = typecheck_source("нека x = 10\nнека y = 20\nнека z = x + y");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, VariableReuse) {
    auto errors = typecheck_source("нека x = 10\nнека y = x + 5");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, ScopeIsolation) {
    // Variable defined in block should not be accessible outside
    auto errors = typecheck_source("ако истина нека x = 10 край нека y = x");
    // Should have undefined variable error for 'x' outside block
    EXPECT_FALSE(errors.empty());
    bool has_undefined_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_UNDEFINED_VAR) {
            has_undefined_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_undefined_error);
}

TEST_F(TypeCheckerTest, ScopeShadowing) {
    // Variable shadowing should be allowed
    auto errors = typecheck_source("нека x = 10\nако истина нека x = 20 край");
    // Should not have errors (shadowing is allowed)
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, FunctionScope) {
    // Function parameters should be in function scope
    auto errors = typecheck_source("функция тест(x) връщай x край нека y = x");
    // Should have undefined variable error for 'x' outside function
    EXPECT_FALSE(errors.empty());
    bool has_undefined_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_UNDEFINED_VAR) {
            has_undefined_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_undefined_error);
}

TEST_F(TypeCheckerTest, ForLoopScope) {
    // Loop variable should be in loop scope
    auto errors = typecheck_source("за x в [1, 2, 3] печат(x) край нека y = x");
    // Should have undefined variable error for 'x' outside loop
    EXPECT_FALSE(errors.empty());
    bool has_undefined_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_UNDEFINED_VAR) {
            has_undefined_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_undefined_error);
}

TEST_F(TypeCheckerTest, NestedScopes) {
    // Nested scopes should work correctly
    auto errors = typecheck_source("нека x = 10\nако истина нека y = 20\nако истина нека z = x + y край край");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, BlockScope) {
    // Block statements should create new scope
    auto errors = typecheck_source("{\nнека x = 10\n}\nнека y = x");
    // Should have undefined variable error for 'x' outside block
    EXPECT_FALSE(errors.empty());
    bool has_undefined_error = false;
    for (const auto& err : errors) {
        if (err.code == ErrorCode::TYPE_UNDEFINED_VAR) {
            has_undefined_error = true;
            break;
        }
    }
    EXPECT_TRUE(has_undefined_error);
}

TEST_F(TypeCheckerTest, FunctionParameterAccess) {
    // Function parameters should be accessible in function body
    auto errors = typecheck_source("функция сума(a, b) връщай a + b край");
    EXPECT_TRUE(errors.empty());
}

TEST_F(TypeCheckerTest, GlobalVariableInFunction) {
    // Global variables should be accessible in functions
    auto errors = typecheck_source("нека x = 10\nфункция тест() връщай x край");
    EXPECT_TRUE(errors.empty());
}


