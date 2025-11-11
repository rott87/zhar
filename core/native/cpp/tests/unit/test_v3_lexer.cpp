/**
 * Unit tests for v3 Lexer
 */

#include <gtest/gtest.h>
#include "zhar/v3/lexer.h"
#include "../../frontend/lexer/token.h"
#include <string>

using namespace zhar::v3::frontend;
using TokenKind = ::zhar::frontend::TokenKind;

class V3LexerTest : public ::testing::Test {
protected:
    void SetUp() override {}
};

TEST_F(V3LexerTest, TokenizeNumber) {
    std::string source = "123";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_FALSE(lexer.has_errors());
    ASSERT_GE(tokens.size(), 2); // Number + EOF
    
    EXPECT_EQ(tokens[0].kind, TokenKind::NUMBER);
    EXPECT_EQ(tokens[0].value, "123");
}

TEST_F(V3LexerTest, TokenizeFloat) {
    std::string source = "45.67";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_FALSE(lexer.has_errors());
    EXPECT_EQ(tokens[0].kind, TokenKind::NUMBER);
    EXPECT_EQ(tokens[0].value, "45.67");
}

TEST_F(V3LexerTest, TokenizeAddition) {
    std::string source = "1 + 2";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_FALSE(lexer.has_errors());
    ASSERT_GE(tokens.size(), 4); // 1, +, 2, EOF
    
    EXPECT_EQ(tokens[0].kind, TokenKind::NUMBER);
    EXPECT_EQ(tokens[0].value, "1");
    EXPECT_EQ(tokens[1].kind, TokenKind::OP_PLUS);
    EXPECT_EQ(tokens[2].kind, TokenKind::NUMBER);
    EXPECT_EQ(tokens[2].value, "2");
}

TEST_F(V3LexerTest, TokenizeLetStatement) {
    std::string source = "нека x = 10";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_FALSE(lexer.has_errors());
    ASSERT_GE(tokens.size(), 4); // нека, x, =, 10, EOF
    
    EXPECT_EQ(tokens[0].kind, TokenKind::KW_НЕКА);
    EXPECT_EQ(tokens[1].kind, TokenKind::IDENTIFIER);
    EXPECT_EQ(tokens[1].value, "x");
    EXPECT_EQ(tokens[2].kind, TokenKind::OP_ASSIGN);
    EXPECT_EQ(tokens[3].kind, TokenKind::NUMBER);
    EXPECT_EQ(tokens[3].value, "10");
}

TEST_F(V3LexerTest, TokenizeString) {
    std::string source = "\"hello\"";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    ASSERT_FALSE(lexer.has_errors());
    EXPECT_EQ(tokens[0].kind, TokenKind::STRING);
    EXPECT_EQ(tokens[0].value, "hello");
}

