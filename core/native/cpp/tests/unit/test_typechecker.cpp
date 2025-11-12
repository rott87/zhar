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


