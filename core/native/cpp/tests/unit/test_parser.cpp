/**
 * Unit tests for Parser (GoogleTest)
 */

#include <gtest/gtest.h>
#include "../../frontend/parser/parser.h"
#include "../../frontend/lexer/token.h"
#include <memory>

using namespace zhar::frontend;

class ParserTest : public ::testing::Test {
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

TEST_F(ParserTest, ParseLetStatement) {
    auto program = parse("нека x = 10");
    
    ASSERT_NE(program, nullptr);
    ASSERT_EQ(program->statements.size(), 1);
    
    auto* let_stmt = dynamic_cast<ast::LetStmt*>(program->statements[0].get());
    ASSERT_NE(let_stmt, nullptr);
    EXPECT_EQ(let_stmt->name, "x");
}

TEST_F(ParserTest, ParsePrintStatement) {
    auto program = parse("печат \"hello\"");
    
    ASSERT_NE(program, nullptr);
    ASSERT_EQ(program->statements.size(), 1);
    
    auto* print_stmt = dynamic_cast<ast::PrintStmt*>(program->statements[0].get());
    ASSERT_NE(print_stmt, nullptr);
}

TEST_F(ParserTest, ParseBinaryExpression) {
    auto program = parse("нека x = 1 + 2");
    
    ASSERT_NE(program, nullptr);
    ASSERT_EQ(program->statements.size(), 1);
    
    auto* let_stmt = dynamic_cast<ast::LetStmt*>(program->statements[0].get());
    ASSERT_NE(let_stmt, nullptr);
    
    auto* binary = dynamic_cast<ast::BinaryExpr*>(let_stmt->value.get());
    ASSERT_NE(binary, nullptr);
    EXPECT_EQ(binary->op, "+");
}

TEST_F(ParserTest, ParseIfStatement) {
    auto program = parse("ако истина тогава печат \"yes\" край");
    
    ASSERT_NE(program, nullptr);
    ASSERT_EQ(program->statements.size(), 1);
    
    auto* if_stmt = dynamic_cast<ast::IfStmt*>(program->statements[0].get());
    ASSERT_NE(if_stmt, nullptr);
    EXPECT_GT(if_stmt->then_branch.size(), 0);
}

TEST_F(ParserTest, ParseWhileStatement) {
    auto program = parse("докато истина печат \"loop\" край");
    
    ASSERT_NE(program, nullptr);
    ASSERT_EQ(program->statements.size(), 1);
    
    auto* while_stmt = dynamic_cast<ast::WhileStmt*>(program->statements[0].get());
    ASSERT_NE(while_stmt, nullptr);
}

TEST_F(ParserTest, ParseFunction) {
    auto program = parse("функция тест() печат \"test\" край");
    
    ASSERT_NE(program, nullptr);
    ASSERT_EQ(program->statements.size(), 1);
    
    auto* func_stmt = dynamic_cast<ast::FunctionStmt*>(program->statements[0].get());
    ASSERT_NE(func_stmt, nullptr);
    EXPECT_EQ(func_stmt->name, "тест");
}

TEST_F(ParserTest, ParseErrorRecovery) {
    std::string source = "нека x = ; нека y = 10";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    Parser parser(tokens);
    auto program = parser.parse();
    
    // Should recover and parse second statement
    ASSERT_NE(program, nullptr);
    ASSERT_GE(program->statements.size(), 1);
    ASSERT_TRUE(parser.has_errors());
}


