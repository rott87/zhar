/**
 * Unit tests for v3 Parser
 */

#include <gtest/gtest.h>
#include "zhar/v3/parser.h"
#include "zhar/v3/lexer.h"
#include <memory>

using namespace zhar::v3::frontend;
namespace ast = ::zhar::frontend::ast;

class V3ParserTest : public ::testing::Test {
protected:
    void SetUp() override {}
    
    std::unique_ptr<ast::Program> parse(const std::string& source) {
        Lexer lexer(source);
        auto tokens = lexer.tokenize();
        if (lexer.has_errors()) {
            return nullptr;
        }
        
        Parser parser(tokens);
        return parser.parse();
    }
};

TEST_F(V3ParserTest, ParseNumber) {
    auto program = parse("123");
    
    ASSERT_NE(program, nullptr);
    ASSERT_EQ(program->statements.size(), 1);
    
    auto* expr_stmt = dynamic_cast<ast::ExprStmt*>(program->statements[0].get());
    ASSERT_NE(expr_stmt, nullptr);
    
    auto* num = dynamic_cast<ast::NumberExpr*>(expr_stmt->expr.get());
    ASSERT_NE(num, nullptr);
    EXPECT_DOUBLE_EQ(num->value, 123.0);
}

TEST_F(V3ParserTest, ParseAddition) {
    auto program = parse("1 + 2");
    
    ASSERT_NE(program, nullptr);
    ASSERT_EQ(program->statements.size(), 1);
    
    auto* expr_stmt = dynamic_cast<ast::ExprStmt*>(program->statements[0].get());
    ASSERT_NE(expr_stmt, nullptr);
    
    auto* binary = dynamic_cast<ast::BinaryExpr*>(expr_stmt->expr.get());
    ASSERT_NE(binary, nullptr);
    EXPECT_EQ(binary->op, "+");
    
    auto* left = dynamic_cast<ast::NumberExpr*>(binary->left.get());
    auto* right = dynamic_cast<ast::NumberExpr*>(binary->right.get());
    ASSERT_NE(left, nullptr);
    ASSERT_NE(right, nullptr);
    EXPECT_DOUBLE_EQ(left->value, 1.0);
    EXPECT_DOUBLE_EQ(right->value, 2.0);
}

TEST_F(V3ParserTest, ParseSubtraction) {
    auto program = parse("5 - 3");
    
    ASSERT_NE(program, nullptr);
    auto* expr_stmt = dynamic_cast<ast::ExprStmt*>(program->statements[0].get());
    auto* binary = dynamic_cast<ast::BinaryExpr*>(expr_stmt->expr.get());
    ASSERT_NE(binary, nullptr);
    EXPECT_EQ(binary->op, "-");
}

TEST_F(V3ParserTest, ParseMultiplication) {
    auto program = parse("2 * 3");
    
    ASSERT_NE(program, nullptr);
    auto* expr_stmt = dynamic_cast<ast::ExprStmt*>(program->statements[0].get());
    auto* binary = dynamic_cast<ast::BinaryExpr*>(expr_stmt->expr.get());
    ASSERT_NE(binary, nullptr);
    EXPECT_EQ(binary->op, "*");
}

TEST_F(V3ParserTest, ParseLetStatement) {
    auto program = parse("нека x = 10");
    
    ASSERT_NE(program, nullptr);
    ASSERT_EQ(program->statements.size(), 1);
    
    auto* let = dynamic_cast<ast::LetStmt*>(program->statements[0].get());
    ASSERT_NE(let, nullptr);
    EXPECT_EQ(let->name, "x");
    
    auto* num = dynamic_cast<ast::NumberExpr*>(let->value.get());
    ASSERT_NE(num, nullptr);
    EXPECT_DOUBLE_EQ(num->value, 10.0);
}

