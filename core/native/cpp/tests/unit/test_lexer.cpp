/**
 * Unit tests for Lexer (GoogleTest)
 */

#include <gtest/gtest.h>
#include "../../frontend/lexer/token.h"
#include <vector>

using namespace zhar::frontend;

class LexerTest : public ::testing::Test {
protected:
    void SetUp() override {}
};

TEST_F(LexerTest, TokenizeSimpleProgram) {
    std::string source = "нека x = 10";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_FALSE(lexer.has_errors());
    ASSERT_GE(tokens.size(), 4);
    
    EXPECT_EQ(tokens[0].kind, TokenKind::KW_НЕКА);
    EXPECT_EQ(tokens[1].kind, TokenKind::IDENTIFIER);
    EXPECT_EQ(tokens[1].value, "x");
    EXPECT_EQ(tokens[2].kind, TokenKind::OP_ASSIGN);
    EXPECT_EQ(tokens[3].kind, TokenKind::NUMBER);
}

TEST_F(LexerTest, TokenizeNumbers) {
    std::string source = "123 45.67 0.5";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_FALSE(lexer.has_errors());
    ASSERT_GE(tokens.size(), 3);
    
    EXPECT_EQ(tokens[0].kind, TokenKind::NUMBER);
    EXPECT_EQ(tokens[0].value, "123");
    EXPECT_EQ(tokens[1].kind, TokenKind::NUMBER);
    EXPECT_EQ(tokens[1].value, "45.67");
    EXPECT_EQ(tokens[2].kind, TokenKind::NUMBER);
    EXPECT_EQ(tokens[2].value, "0.5");
}

TEST_F(LexerTest, TokenizeStrings) {
    std::string source = "\"hello\" 'world'";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_FALSE(lexer.has_errors());
    ASSERT_GE(tokens.size(), 2);
    
    EXPECT_EQ(tokens[0].kind, TokenKind::STRING);
    EXPECT_EQ(tokens[0].value, "hello");
    EXPECT_EQ(tokens[1].kind, TokenKind::STRING);
    EXPECT_EQ(tokens[1].value, "world");
}

TEST_F(LexerTest, TokenizeKeywords) {
    std::string source = "ако иначе докато функция връщай";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_FALSE(lexer.has_errors());
    EXPECT_EQ(tokens[0].kind, TokenKind::KW_АКО);
    EXPECT_EQ(tokens[1].kind, TokenKind::KW_ИНАЧЕ);
    EXPECT_EQ(tokens[2].kind, TokenKind::KW_ДОКАТО);
    EXPECT_EQ(tokens[3].kind, TokenKind::KW_ФУНКЦИЯ);
    EXPECT_EQ(tokens[4].kind, TokenKind::KW_ВРЪЩАЙ);
}

TEST_F(LexerTest, TokenizeOperators) {
    std::string source = "+ - * / % == != < <= > >=";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_FALSE(lexer.has_errors());
    EXPECT_EQ(tokens[0].kind, TokenKind::OP_PLUS);
    EXPECT_EQ(tokens[1].kind, TokenKind::OP_MINUS);
    EXPECT_EQ(tokens[2].kind, TokenKind::OP_MULTIPLY);
    EXPECT_EQ(tokens[3].kind, TokenKind::OP_DIVIDE);
    EXPECT_EQ(tokens[4].kind, TokenKind::OP_MODULO);
    EXPECT_EQ(tokens[5].kind, TokenKind::OP_EQ);
    EXPECT_EQ(tokens[6].kind, TokenKind::OP_NE);
    EXPECT_EQ(tokens[7].kind, TokenKind::OP_LT);
    EXPECT_EQ(tokens[8].kind, TokenKind::OP_LE);
    EXPECT_EQ(tokens[9].kind, TokenKind::OP_GT);
    EXPECT_EQ(tokens[10].kind, TokenKind::OP_GE);
}

TEST_F(LexerTest, UnterminatedString) {
    std::string source = "\"unterminated";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_TRUE(lexer.has_errors());
    auto errors = lexer.get_errors();
    ASSERT_GT(errors.size(), 0);
}

TEST_F(LexerTest, SourceLocation) {
    std::string source = "нека\nx = 10";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_FALSE(lexer.has_errors());
    ASSERT_GE(tokens.size(), 4);
    
    // First token should be on line 1
    EXPECT_EQ(tokens[0].span.start_line, 1);
    
    // 'x' should be on line 2
    EXPECT_EQ(tokens[1].span.start_line, 2);
}


