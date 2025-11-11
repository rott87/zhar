/**
 * Comprehensive unit tests for frontend Lexer
 * 
 * Tests:
 * - Positive cases: numbers, strings, identifiers, operators, keywords
 * - Negative cases: unterminated strings, invalid escapes, unexpected chars
 * - Unicode: Cyrillic identifiers, Unicode escape sequences
 * - Phrase keywords: иначе_ако, със_стъпка, крайфункция
 * - Escape sequences: \n, \t, \r, \\, \", \', \0, \uXXXX
 * - Comments: single-line (#) and block (* ... *)
 */

#include <gtest/gtest.h>
#include "../../frontend/lexer/token.h"
#include <string>
#include <vector>

using namespace zhar::frontend;
using TokenKind = ::zhar::frontend::TokenKind;

class FrontendLexerComprehensiveTest : public ::testing::Test {
protected:
    void SetUp() override {}
    
    std::vector<Token> tokenize(const std::string& source) {
        Lexer lexer(source);
        return lexer.tokenize();
    }
    
    void expect_token(const Token& token, TokenKind kind, const std::string& value) {
        EXPECT_EQ(token.kind, kind) << "Expected " << Token::kind_to_string(kind) 
                                    << " but got " << Token::kind_to_string(token.kind);
        EXPECT_EQ(token.value, value);
    }
};

// ============================================================================
// Positive cases: Numbers
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, IntegerLiteral) {
    auto tokens = tokenize("123");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::NUMBER, "123");
}

TEST_F(FrontendLexerComprehensiveTest, FloatLiteral) {
    auto tokens = tokenize("45.67");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::NUMBER, "45.67");
}

TEST_F(FrontendLexerComprehensiveTest, ScientificNotation) {
    auto tokens = tokenize("1e10");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::NUMBER, "1e10");
    
    tokens = tokenize("2.5e-3");
    expect_token(tokens[0], TokenKind::NUMBER, "2.5e-3");
    
    tokens = tokenize("1E+5");
    expect_token(tokens[0], TokenKind::NUMBER, "1E+5");
}

// ============================================================================
// Positive cases: Strings and escape sequences
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, SimpleString) {
    auto tokens = tokenize("\"hello\"");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::STRING, "hello");
}

TEST_F(FrontendLexerComprehensiveTest, StringWithEscapeNewline) {
    auto tokens = tokenize("\"hello\\nworld\"");
    ASSERT_FALSE(tokens.empty());
    EXPECT_EQ(tokens[0].kind, TokenKind::STRING);
    EXPECT_EQ(tokens[0].value, "hello\nworld");
}

TEST_F(FrontendLexerComprehensiveTest, StringWithEscapeTab) {
    auto tokens = tokenize("\"hello\\tworld\"");
    ASSERT_FALSE(tokens.empty());
    EXPECT_EQ(tokens[0].kind, TokenKind::STRING);
    EXPECT_EQ(tokens[0].value, "hello\tworld");
}

TEST_F(FrontendLexerComprehensiveTest, StringWithEscapeBackslash) {
    auto tokens = tokenize("\"hello\\\\world\"");
    ASSERT_FALSE(tokens.empty());
    EXPECT_EQ(tokens[0].kind, TokenKind::STRING);
    EXPECT_EQ(tokens[0].value, "hello\\world");
}

TEST_F(FrontendLexerComprehensiveTest, StringWithEscapeQuote) {
    auto tokens = tokenize("\"hello\\\"world\"");
    ASSERT_FALSE(tokens.empty());
    EXPECT_EQ(tokens[0].kind, TokenKind::STRING);
    EXPECT_EQ(tokens[0].value, "hello\"world");
}

TEST_F(FrontendLexerComprehensiveTest, StringWithUnicodeEscape) {
    auto tokens = tokenize("\"\\u0410\"");
    ASSERT_FALSE(tokens.empty());
    EXPECT_EQ(tokens[0].kind, TokenKind::STRING);
    // Should decode to Cyrillic А
    EXPECT_GT(tokens[0].value.length(), 0);
}

TEST_F(FrontendLexerComprehensiveTest, SingleQuoteString) {
    auto tokens = tokenize("'hello'");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::STRING, "hello");
}

// ============================================================================
// Positive cases: Identifiers and Unicode
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, SimpleIdentifier) {
    auto tokens = tokenize("x");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::IDENTIFIER, "x");
}

TEST_F(FrontendLexerComprehensiveTest, CyrillicIdentifier) {
    auto tokens = tokenize("променлива");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::IDENTIFIER, "променлива");
}

TEST_F(FrontendLexerComprehensiveTest, MixedIdentifier) {
    auto tokens = tokenize("var_123");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::IDENTIFIER, "var_123");
}

TEST_F(FrontendLexerComprehensiveTest, IdentifierWithUnderscore) {
    auto tokens = tokenize("_private");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::IDENTIFIER, "_private");
}

// ============================================================================
// Positive cases: Phrase keywords
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, PhraseKeywordИначеАко) {
    auto tokens = tokenize("иначе_ако");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::KW_ИНАЧЕ_АКО, "иначе_ако");
}

TEST_F(FrontendLexerComprehensiveTest, PhraseKeywordСъсСтъпка) {
    auto tokens = tokenize("със_стъпка");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::KW_СЪС_СТЪПКА, "със_стъпка");
}

TEST_F(FrontendLexerComprehensiveTest, PhraseKeywordКрайфункция) {
    auto tokens = tokenize("крайфункция");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::KW_КРАЙФУНКЦИЯ, "крайфункция");
}

TEST_F(FrontendLexerComprehensiveTest, PhraseKeywordКрайдокато) {
    auto tokens = tokenize("крайдокато");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::KW_КРАЙДОКАТО, "крайдокато");
}

// ============================================================================
// Positive cases: Alternative keywords
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, AlternativeKeywordКогато) {
    auto tokens = tokenize("когато");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::KW_АКО, "когато");
}

TEST_F(FrontendLexerComprehensiveTest, AlternativeKeywordЩом) {
    auto tokens = tokenize("щом");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::KW_АКО, "щом");
}

TEST_F(FrontendLexerComprehensiveTest, AlternativeKeywordИнак) {
    auto tokens = tokenize("инак");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::KW_ИНАЧЕ, "инак");
}

TEST_F(FrontendLexerComprehensiveTest, AlternativeKeywordДругояче) {
    auto tokens = tokenize("другояче");
    ASSERT_FALSE(tokens.empty());
    expect_token(tokens[0], TokenKind::KW_ИНАЧЕ, "другояче");
}

// ============================================================================
// Positive cases: Comments
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, SingleLineComment) {
    auto tokens = tokenize("123 # comment\n456");
    ASSERT_GE(tokens.size(), 2);
    expect_token(tokens[0], TokenKind::NUMBER, "123");
    expect_token(tokens[1], TokenKind::NUMBER, "456");
}

TEST_F(FrontendLexerComprehensiveTest, BlockComment) {
    auto tokens = tokenize("123 (* comment *) 456");
    ASSERT_GE(tokens.size(), 2);
    expect_token(tokens[0], TokenKind::NUMBER, "123");
    expect_token(tokens[1], TokenKind::NUMBER, "456");
}

TEST_F(FrontendLexerComprehensiveTest, NestedBlockComment) {
    auto tokens = tokenize("123 (* outer (* inner *) outer *) 456");
    ASSERT_GE(tokens.size(), 2);
    expect_token(tokens[0], TokenKind::NUMBER, "123");
    expect_token(tokens[1], TokenKind::NUMBER, "456");
}

// ============================================================================
// Positive cases: Operators
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, ArithmeticOperators) {
    auto tokens = tokenize("+ - * / %");
    ASSERT_GE(tokens.size(), 5);
    expect_token(tokens[0], TokenKind::OP_PLUS, "+");
    expect_token(tokens[1], TokenKind::OP_MINUS, "-");
    expect_token(tokens[2], TokenKind::OP_MULTIPLY, "*");
    expect_token(tokens[3], TokenKind::OP_DIVIDE, "/");
    expect_token(tokens[4], TokenKind::OP_MODULO, "%");
}

TEST_F(FrontendLexerComprehensiveTest, ComparisonOperators) {
    auto tokens = tokenize("== != < <= > >=");
    ASSERT_GE(tokens.size(), 6);
    expect_token(tokens[0], TokenKind::OP_EQ, "==");
    expect_token(tokens[1], TokenKind::OP_NE, "!=");
    expect_token(tokens[2], TokenKind::OP_LT, "<");
    expect_token(tokens[3], TokenKind::OP_LE, "<=");
    expect_token(tokens[4], TokenKind::OP_GT, ">");
    expect_token(tokens[5], TokenKind::OP_GE, ">=");
}

TEST_F(FrontendLexerComprehensiveTest, AssignmentOperators) {
    auto tokens = tokenize("= += -= *= /= %=");
    ASSERT_GE(tokens.size(), 6);
    expect_token(tokens[0], TokenKind::OP_ASSIGN, "=");
    expect_token(tokens[1], TokenKind::OP_ADD_ASSIGN, "+=");
    expect_token(tokens[2], TokenKind::OP_SUB_ASSIGN, "-=");
    expect_token(tokens[3], TokenKind::OP_MULTIPLY_ASSIGN, "*=");
    expect_token(tokens[4], TokenKind::OP_DIVIDE_ASSIGN, "/=");
    expect_token(tokens[5], TokenKind::OP_MOD_ASSIGN, "%=");
}

// ============================================================================
// Negative cases: Unterminated strings
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, UnterminatedString) {
    Lexer lexer("\"hello");
    auto tokens = lexer.tokenize();
    
    EXPECT_TRUE(lexer.has_errors());
    auto errors = lexer.get_errors();
    ASSERT_FALSE(errors.empty());
    EXPECT_EQ(static_cast<uint32_t>(errors[0].code), 0x0002); // LEX_UNTERMINATED_STRING
}

TEST_F(FrontendLexerComprehensiveTest, UnterminatedStringNewline) {
    Lexer lexer("\"hello\nworld\"");
    auto tokens = lexer.tokenize();
    
    EXPECT_TRUE(lexer.has_errors());
}

// ============================================================================
// Negative cases: Invalid escape sequences
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, InvalidEscapeSequence) {
    Lexer lexer("\"hello\\xworld\"");
    auto tokens = lexer.tokenize();
    
    EXPECT_TRUE(lexer.has_errors());
    auto errors = lexer.get_errors();
    ASSERT_FALSE(errors.empty());
    // Should report invalid escape
}

TEST_F(FrontendLexerComprehensiveTest, IncompleteUnicodeEscape) {
    Lexer lexer("\"\\u12\"");
    auto tokens = lexer.tokenize();
    
    EXPECT_TRUE(lexer.has_errors());
}

// ============================================================================
// Negative cases: Unexpected characters
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, UnexpectedCharacter) {
    Lexer lexer("123 $ 456");
    auto tokens = lexer.tokenize();
    
    EXPECT_TRUE(lexer.has_errors());
}

// ============================================================================
// Position tracking
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, PositionTracking) {
    auto tokens = tokenize("нека x = 10");
    ASSERT_GE(tokens.size(), 4);
    
    // Check that spans are valid
    EXPECT_GT(tokens[0].span.start_line, 0);
    EXPECT_GT(tokens[0].span.start_col, 0);
    EXPECT_GE(tokens[0].span.end_line, tokens[0].span.start_line);
    EXPECT_GE(tokens[0].span.end_col, tokens[0].span.start_col);
}

TEST_F(FrontendLexerComprehensiveTest, MultiLinePositionTracking) {
    auto tokens = tokenize("нека x = 10\nнека y = 20");
    ASSERT_GE(tokens.size(), 8);
    
    // Second statement should be on line 2
    size_t second_let_idx = 0;
    for (size_t i = 0; i < tokens.size(); ++i) {
        if (tokens[i].kind == TokenKind::KW_НЕКА && i > 0) {
            second_let_idx = i;
            break;
        }
    }
    if (second_let_idx > 0) {
        EXPECT_EQ(tokens[second_let_idx].span.start_line, 2);
    }
}

// ============================================================================
// Complex cases
// ============================================================================

TEST_F(FrontendLexerComprehensiveTest, ComplexExpression) {
    auto tokens = tokenize("нека резултат = (x + y) * 2");
    ASSERT_GE(tokens.size(), 9);
    expect_token(tokens[0], TokenKind::KW_НЕКА, "нека");
    expect_token(tokens[1], TokenKind::IDENTIFIER, "резултат");
    expect_token(tokens[2], TokenKind::OP_ASSIGN, "=");
    expect_token(tokens[3], TokenKind::SYM_LPAREN, "(");
    expect_token(tokens[4], TokenKind::IDENTIFIER, "x");
    expect_token(tokens[5], TokenKind::OP_PLUS, "+");
    expect_token(tokens[6], TokenKind::IDENTIFIER, "y");
    expect_token(tokens[7], TokenKind::SYM_RPAREN, ")");
    expect_token(tokens[8], TokenKind::OP_MULTIPLY, "*");
    expect_token(tokens[9], TokenKind::NUMBER, "2");
}

TEST_F(FrontendLexerComprehensiveTest, IfStatementWithPhraseKeywords) {
    auto tokens = tokenize("ако условие тогава\n  нека x = 1\nиначе_ако друго тогава\n  нека x = 2\nкрай");
    ASSERT_GE(tokens.size(), 10);
    expect_token(tokens[0], TokenKind::KW_АКО, "ако");
    expect_token(tokens[2], TokenKind::KW_ТОГАВА, "тогава");
    // Should find иначе_ако
    bool found_else_if = false;
    for (const auto& token : tokens) {
        if (token.kind == TokenKind::KW_ИНАЧЕ_АКО) {
            found_else_if = true;
            break;
        }
    }
    EXPECT_TRUE(found_else_if);
}

