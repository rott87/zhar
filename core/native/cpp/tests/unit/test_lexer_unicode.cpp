/**
 * Unit tests for Unicode-first Lexer
 */

#include <gtest/gtest.h>
#include "frontend/lexer/token.h"
#include <string>

using namespace zhar::frontend;
using TokenKind = ::zhar::frontend::TokenKind;

class UnicodeLexerTest : public ::testing::Test {
protected:
    void SetUp() override {}
    
    std::vector<Token> tokenize(const std::string& source) {
        Lexer lexer(source);
        return lexer.tokenize();
    }
};

// Test Unicode identifiers (Cyrillic)
TEST_F(UnicodeLexerTest, CyrillicIdentifiers) {
    auto tokens = tokenize("променлива = 10");
    
    ASSERT_GE(tokens.size(), 3);
    EXPECT_EQ(tokens[0].kind, TokenKind::IDENTIFIER);
    EXPECT_EQ(tokens[0].value, "променлива");
    EXPECT_EQ(tokens[1].kind, TokenKind::OP_ASSIGN);
    EXPECT_EQ(tokens[2].kind, TokenKind::NUMBER);
}

// Test phrasal keywords
TEST_F(UnicodeLexerTest, PhrasalKeywords) {
    // Test "иначе_ако"
    {
        auto tokens = tokenize("иначе_ако");
        ASSERT_GE(tokens.size(), 1);
        EXPECT_EQ(tokens[0].kind, TokenKind::KW_ИНАЧЕ_АКО);
        EXPECT_EQ(tokens[0].value, "иначе_ако");
    }
    
    // Test "със_стъпка"
    {
        auto tokens = tokenize("със_стъпка");
        ASSERT_GE(tokens.size(), 1);
        EXPECT_EQ(tokens[0].kind, TokenKind::KW_СЪС_СТЪПКА);
        EXPECT_EQ(tokens[0].value, "със_стъпка");
    }
    
    // Test "крайфункция"
    {
        auto tokens = tokenize("крайфункция");
        ASSERT_GE(tokens.size(), 1);
        EXPECT_EQ(tokens[0].kind, TokenKind::KW_КРАЙФУНКЦИЯ);
        EXPECT_EQ(tokens[0].value, "крайфункция");
    }
}

// Test keyword normalization (alternatives)
TEST_F(UnicodeLexerTest, KeywordAlternatives) {
    // "когато" and "щом" should map to KW_АКО
    {
        auto tokens = tokenize("когато");
        ASSERT_GE(tokens.size(), 1);
        EXPECT_EQ(tokens[0].kind, TokenKind::KW_АКО);
    }
    
    {
        auto tokens = tokenize("щом");
        ASSERT_GE(tokens.size(), 1);
        EXPECT_EQ(tokens[0].kind, TokenKind::KW_АКО);
    }
    
    // "повтаряй" should map to KW_ДОКАТО
    {
        auto tokens = tokenize("повтаряй");
        ASSERT_GE(tokens.size(), 1);
        EXPECT_EQ(tokens[0].kind, TokenKind::KW_ДОКАТО);
    }
}

// Test block comments
TEST_F(UnicodeLexerTest, BlockComments) {
    auto tokens = tokenize("нека x = 10 (* коментар *) нека y = 20");
    
    ASSERT_GE(tokens.size(), 7); // нека, x, =, 10, нека, y, =, 20, EOF
    EXPECT_EQ(tokens[0].kind, TokenKind::KW_НЕКА);
    EXPECT_EQ(tokens[4].kind, TokenKind::KW_НЕКА);
}

// Test nested block comments
TEST_F(UnicodeLexerTest, NestedBlockComments) {
    auto tokens = tokenize("нека x = 10 (* коментар (* вложен *) тук *) нека y = 20");
    
    ASSERT_GE(tokens.size(), 7);
    EXPECT_EQ(tokens[0].kind, TokenKind::KW_НЕКА);
    EXPECT_EQ(tokens[4].kind, TokenKind::KW_НЕКА);
}

// Test string escapes
TEST_F(UnicodeLexerTest, StringEscapes) {
    auto tokens = tokenize("\"здравей\\nсвят\"");
    
    ASSERT_GE(tokens.size(), 1);
    EXPECT_EQ(tokens[0].kind, TokenKind::STRING);
    EXPECT_EQ(tokens[0].value, "здравей\nсвят");
}

// Test number formats
TEST_F(UnicodeLexerTest, NumberFormats) {
    // Integer
    {
        auto tokens = tokenize("42");
        ASSERT_GE(tokens.size(), 1);
        EXPECT_EQ(tokens[0].kind, TokenKind::NUMBER);
        EXPECT_EQ(tokens[0].value, "42");
    }
    
    // Float
    {
        auto tokens = tokenize("3.14");
        ASSERT_GE(tokens.size(), 1);
        EXPECT_EQ(tokens[0].kind, TokenKind::NUMBER);
        EXPECT_EQ(tokens[0].value, "3.14");
    }
    
    // Scientific notation
    {
        auto tokens = tokenize("1e10");
        ASSERT_GE(tokens.size(), 1);
        EXPECT_EQ(tokens[0].kind, TokenKind::NUMBER);
    }
}

// Test position tracking
TEST_F(UnicodeLexerTest, PositionTracking) {
    std::string source = "нека x = 10\nнека y = 20";
    auto tokens = tokenize(source);
    
    ASSERT_GE(tokens.size(), 8);
    
    // First "нека" should be at line 1
    EXPECT_EQ(tokens[0].span.start_line, 1);
    EXPECT_EQ(tokens[0].span.start_col, 1);
    
    // Second "нека" should be at line 2
    EXPECT_EQ(tokens[4].span.start_line, 2);
    EXPECT_EQ(tokens[4].span.start_col, 1);
}

// Test error recovery
TEST_F(UnicodeLexerTest, ErrorRecovery) {
    std::string source = "нека x = @ невалидно\nнека y = 10";
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    // Should have errors
    ASSERT_TRUE(lexer.has_errors());
    
    // Should still parse second statement
    bool found_second_let = false;
    for (const auto& token : tokens) {
        if (token.kind == TokenKind::KW_НЕКА && token.span.start_line == 2) {
            found_second_let = true;
            break;
        }
    }
    EXPECT_TRUE(found_second_let);
}

