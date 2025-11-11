/**
 * Comprehensive unit tests for frontend Parser
 * 
 * Tests all grammar constructions:
 * - Expressions: unary, binary, calls, assignments, indexing, slicing, attribute access
 * - Statements: let, const, print, if/else, while, for, function, return, import, blocks
 * - Literals: numbers, strings, booleans, null, lists, dicts
 */

#include <gtest/gtest.h>
#include "../../frontend/parser/parser.h"
#include "../../frontend/lexer/token.h"
#include "../../frontend/ast/node.h"
#include <memory>
#include <string>

using namespace zhar::frontend;
namespace ast = ::zhar::frontend::ast;

class FrontendParserComprehensiveTest : public ::testing::Test {
protected:
    void SetUp() override {}
    
    std::unique_ptr<ast::Program> parse(const std::string& source) {
        Lexer lexer(source);
        auto tokens = lexer.tokenize();
        if (lexer.has_errors()) {
            return nullptr;
        }
        
        Parser parser(tokens);
        auto program = parser.parse();
        return program;
    }
    
    template<typename T>
    T* expect_type(ast::Stmt* stmt, const std::string& msg = "") {
        T* result = dynamic_cast<T*>(stmt);
        ASSERT_NE(result, nullptr) << msg;
        return result;
    }
    
    template<typename T>
    T* expect_type(ast::Expr* expr, const std::string& msg = "") {
        T* result = dynamic_cast<T*>(expr);
        ASSERT_NE(result, nullptr) << msg;
        return result;
    }
};

// ============================================================================
// Expressions: Unary
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, UnaryMinus) {
    auto program = parse("-5");
    ASSERT_NE(program, nullptr);
    ASSERT_EQ(program->statements.size(), 1);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* unary = expect_type<ast::UnaryExpr>(expr_stmt->expr.get());
    EXPECT_EQ(unary->op, "-");
}

TEST_F(FrontendParserComprehensiveTest, UnaryNot) {
    auto program = parse("!true");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* unary = expect_type<ast::UnaryExpr>(expr_stmt->expr.get());
    EXPECT_EQ(unary->op, "!");
}

TEST_F(FrontendParserComprehensiveTest, UnaryKeywordНе) {
    auto program = parse("не истина");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* unary = expect_type<ast::UnaryExpr>(expr_stmt->expr.get());
    EXPECT_EQ(unary->op, "не");
}

// ============================================================================
// Expressions: Binary with precedence
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, BinaryPrecedenceMultiplicationBeforeAddition) {
    auto program = parse("1 + 2 * 3");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* binary = expect_type<ast::BinaryExpr>(expr_stmt->expr.get());
    EXPECT_EQ(binary->op, "+");  // Addition should be outer
    
    auto* right = expect_type<ast::BinaryExpr>(binary->right.get());
    EXPECT_EQ(right->op, "*");  // Multiplication should be inner
}

TEST_F(FrontendParserComprehensiveTest, BinaryPrecedenceAdditionBeforeComparison) {
    auto program = parse("1 + 2 < 5");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* binary = expect_type<ast::BinaryExpr>(expr_stmt->expr.get());
    EXPECT_EQ(binary->op, "<");  // Comparison should be outer
}

TEST_F(FrontendParserComprehensiveTest, BinaryLogicalAndBeforeOr) {
    auto program = parse("истина и лъжа или истина");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* binary = expect_type<ast::BinaryExpr>(expr_stmt->expr.get());
    EXPECT_EQ(binary->op, "или");  // OR should be outer
}

// ============================================================================
// Expressions: Function calls
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, FunctionCallNoArgs) {
    auto program = parse("функция()");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* call = expect_type<ast::CallExpr>(expr_stmt->expr.get());
    EXPECT_EQ(call->args.size(), 0);
}

TEST_F(FrontendParserComprehensiveTest, FunctionCallWithArgs) {
    auto program = parse("функция(1, 2, 3)");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* call = expect_type<ast::CallExpr>(expr_stmt->expr.get());
    EXPECT_EQ(call->args.size(), 3);
}

TEST_F(FrontendParserComprehensiveTest, NestedFunctionCalls) {
    auto program = parse("f(g(1))");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* outer_call = expect_type<ast::CallExpr>(expr_stmt->expr.get());
    EXPECT_EQ(outer_call->args.size(), 1);
    
    auto* inner_call = expect_type<ast::CallExpr>(outer_call->args[0].get());
    EXPECT_EQ(inner_call->args.size(), 1);
}

// ============================================================================
// Expressions: Indexing and slicing
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, IndexExpression) {
    auto program = parse("списък[0]");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* index = expect_type<ast::IndexExpr>(expr_stmt->expr.get());
    ASSERT_NE(index->index, nullptr);
}

TEST_F(FrontendParserComprehensiveTest, SliceExpression) {
    auto program = parse("списък[1:5]");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* slice = expect_type<ast::SliceExpr>(expr_stmt->expr.get());
    ASSERT_NE(slice->start, nullptr);
    ASSERT_NE(slice->end, nullptr);
}

TEST_F(FrontendParserComprehensiveTest, SliceExpressionWithStep) {
    auto program = parse("списък[1:5:2]");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* slice = expect_type<ast::SliceExpr>(expr_stmt->expr.get());
    ASSERT_NE(slice->step, nullptr);
}

// ============================================================================
// Expressions: Attribute access
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, AttributeAccess) {
    auto program = parse("обект.атрибут");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* attr = expect_type<ast::AttributeAccessExpr>(expr_stmt->expr.get());
    EXPECT_EQ(attr->attribute, "атрибут");
}

// ============================================================================
// Expressions: Assignment
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, AssignmentExpression) {
    auto program = parse("x = 10");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* assign = expect_type<ast::AssignmentExpr>(expr_stmt->expr.get());
    EXPECT_EQ(assign->name, "x");
}

// ============================================================================
// Statements: Let and Const
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, LetStatement) {
    auto program = parse("нека x = 10");
    ASSERT_NE(program, nullptr);
    
    auto* let = expect_type<ast::LetStmt>(program->statements[0].get());
    EXPECT_EQ(let->name, "x");
    auto* num = expect_type<ast::NumberExpr>(let->value.get());
    EXPECT_DOUBLE_EQ(num->value, 10.0);
}

TEST_F(FrontendParserComprehensiveTest, ConstStatement) {
    auto program = parse("константа PI = 3.14");
    ASSERT_NE(program, nullptr);
    
    auto* const_stmt = expect_type<ast::ConstStmt>(program->statements[0].get());
    EXPECT_EQ(const_stmt->name, "PI");
}

// ============================================================================
// Statements: Print
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, PrintStatement) {
    auto program = parse("печат(123)");
    ASSERT_NE(program, nullptr);
    
    auto* print = expect_type<ast::PrintStmt>(program->statements[0].get());
    ASSERT_NE(print->expr, nullptr);
}

// ============================================================================
// Statements: If/Else
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, IfStatement) {
    auto program = parse("ако условие тогава\n  нека x = 1\nкрай");
    ASSERT_NE(program, nullptr);
    
    auto* if_stmt = expect_type<ast::IfStmt>(program->statements[0].get());
    ASSERT_NE(if_stmt->condition, nullptr);
    EXPECT_GT(if_stmt->then_branch.size(), 0);
}

TEST_F(FrontendParserComprehensiveTest, IfElseStatement) {
    auto program = parse("ако условие тогава\n  нека x = 1\nиначе\n  нека x = 2\nкрай");
    ASSERT_NE(program, nullptr);
    
    auto* if_stmt = expect_type<ast::IfStmt>(program->statements[0].get());
    EXPECT_GT(if_stmt->else_branch.size(), 0);
}

// ============================================================================
// Statements: While
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, WhileStatement) {
    auto program = parse("докато условие\n  нека x = x + 1\nкрай");
    ASSERT_NE(program, nullptr);
    
    auto* while_stmt = expect_type<ast::WhileStmt>(program->statements[0].get());
    ASSERT_NE(while_stmt->condition, nullptr);
    EXPECT_GT(while_stmt->body.size(), 0);
}

// ============================================================================
// Statements: For
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, ForStatement) {
    auto program = parse("за елемент в списък\n  печат(елемент)\nкрай");
    ASSERT_NE(program, nullptr);
    
    auto* for_stmt = expect_type<ast::ForStmt>(program->statements[0].get());
    EXPECT_EQ(for_stmt->variable, "елемент");
    ASSERT_NE(for_stmt->iterable, nullptr);
    EXPECT_GT(for_stmt->body.size(), 0);
}

// ============================================================================
// Statements: Function
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, FunctionStatement) {
    auto program = parse("функция сума(a, b)\n  връщай a + b\nкрай");
    ASSERT_NE(program, nullptr);
    
    auto* func = expect_type<ast::FunctionStmt>(program->statements[0].get());
    EXPECT_EQ(func->name, "сума");
    EXPECT_EQ(func->params.size(), 2);
    EXPECT_GT(func->body.size(), 0);
}

// ============================================================================
// Statements: Return
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, ReturnStatementWithValue) {
    auto program = parse("връщай 42");
    ASSERT_NE(program, nullptr);
    
    auto* ret = expect_type<ast::ReturnStmt>(program->statements[0].get());
    ASSERT_NE(ret->value, nullptr);
}

TEST_F(FrontendParserComprehensiveTest, ReturnStatementWithoutValue) {
    auto program = parse("връщай");
    ASSERT_NE(program, nullptr);
    
    auto* ret = expect_type<ast::ReturnStmt>(program->statements[0].get());
    // Value may be null
}

// ============================================================================
// Statements: Import
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, ImportStatement) {
    auto program = parse("импортирай \"модул\"");
    ASSERT_NE(program, nullptr);
    
    auto* import = expect_type<ast::ImportStmt>(program->statements[0].get());
    EXPECT_EQ(import->module, "модул");
}

TEST_F(FrontendParserComprehensiveTest, ImportStatementWithAlias) {
    auto program = parse("импортирай \"модул\" като м");
    ASSERT_NE(program, nullptr);
    
    auto* import = expect_type<ast::ImportStmt>(program->statements[0].get());
    EXPECT_EQ(import->alias, "м");
}

// ============================================================================
// Statements: Block
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, BlockStatement) {
    auto program = parse("{\n  нека x = 1\n  нека y = 2\n}");
    ASSERT_NE(program, nullptr);
    
    auto* block = expect_type<ast::BlockStmt>(program->statements[0].get());
    EXPECT_EQ(block->statements.size(), 2);
}

// ============================================================================
// Literals: Lists and Dicts
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, ListLiteral) {
    auto program = parse("[1, 2, 3]");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* list = expect_type<ast::ListExpr>(expr_stmt->expr.get());
    EXPECT_EQ(list->elements.size(), 3);
}

TEST_F(FrontendParserComprehensiveTest, DictLiteral) {
    auto program = parse("{\"ключ\": \"стойност\"}");
    ASSERT_NE(program, nullptr);
    
    auto* expr_stmt = expect_type<ast::ExprStmt>(program->statements[0].get());
    auto* dict = expect_type<ast::DictExpr>(expr_stmt->expr.get());
    EXPECT_EQ(dict->pairs.size(), 1);
}

// ============================================================================
// Complex cases
// ============================================================================

TEST_F(FrontendParserComprehensiveTest, ComplexProgram) {
    std::string source = R"(
нека x = 10
нека y = 20
ако x < y тогава
  печат("x е по-малко")
иначе
  печат("y е по-малко")
край
)";
    
    auto program = parse(source);
    ASSERT_NE(program, nullptr);
    EXPECT_GE(program->statements.size(), 3);
}

TEST_F(FrontendParserComprehensiveTest, NestedExpressions) {
    auto program = parse("нека резултат = (x + y) * (a - b)");
    ASSERT_NE(program, nullptr);
    
    auto* let = expect_type<ast::LetStmt>(program->statements[0].get());
    auto* binary = expect_type<ast::BinaryExpr>(let->value.get());
    EXPECT_EQ(binary->op, "*");
}

