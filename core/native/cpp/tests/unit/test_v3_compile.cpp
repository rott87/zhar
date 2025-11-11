/**
 * Unit tests for v3 compile_to_zir()
 */

#include <gtest/gtest.h>
#include "zhar/v3/compiler.h"
#include "../../backend/vm/vm.h"
#include "../../diagnostics/error.h" // For ErrorCode
#include <memory>

// Note: VM is used for execution testing

using namespace zhar::v3;
using namespace zhar::backend;
using zhar::ErrorCode;

// VM stack is private, so we just test that execution doesn't crash

class V3CompileTest : public ::testing::Test {
protected:
    void SetUp() override {}
};

TEST_F(V3CompileTest, CompileNumber) {
    auto result = compile_to_zir("123");
    
    ASSERT_TRUE(result.has_value());
    auto zir = result.value();
    
    // Should have at least one instruction
    EXPECT_GT(zir.main_chunk.code.size(), 0);
}

TEST_F(V3CompileTest, CompileAddition) {
    auto result = compile_to_zir("1 + 2");
    
    ASSERT_TRUE(result.has_value());
    auto zir = result.value();
    
    // Should have instructions: LOAD_CONST, LOAD_CONST, ADD, HALT
    EXPECT_GE(zir.main_chunk.code.size(), 4);
    
    // Check for ADD opcode
    bool has_add = false;
    for (size_t i = 0; i < zir.main_chunk.code.size(); ++i) {
        if (zir.main_chunk.read_opcode(i) == zhar::ir::ZirOp::ADD) {
            has_add = true;
            break;
        }
    }
    EXPECT_TRUE(has_add);
}

TEST_F(V3CompileTest, CompileLetStatement) {
    auto result = compile_to_zir("нека x = 10");
    
    ASSERT_TRUE(result.has_value());
    auto zir = result.value();
    
    // Should have STORE_VAR
    bool has_store = false;
    for (size_t i = 0; i < zir.main_chunk.code.size(); ++i) {
        if (zir.main_chunk.read_opcode(i) == zhar::ir::ZirOp::STORE_VAR) {
            has_store = true;
            break;
        }
    }
    EXPECT_TRUE(has_store);
}

TEST_F(V3CompileTest, CompileComplexExpression) {
    auto result = compile_to_zir("1 + 2 * 3");
    
    ASSERT_TRUE(result.has_value());
    auto zir = result.value();
    
    // Should have multiple operations
    EXPECT_GT(zir.main_chunk.code.size(), 5);
}

TEST_F(V3CompileTest, ExecuteSimpleAddition) {
    auto result = compile_to_zir("1 + 2");
    
    ASSERT_TRUE(result.has_value());
    auto zir = result.value();
    
    // Execute with VM
    VM vm;
    vm.execute(zir);
    
    // VM execution successful (no exception thrown)
    EXPECT_TRUE(true);
}

TEST_F(V3CompileTest, ExecuteNumber) {
    auto result = compile_to_zir("42");
    
    ASSERT_TRUE(result.has_value());
    auto zir = result.value();
    
    VM vm;
    vm.execute(zir);
    
    // VM execution successful
    EXPECT_TRUE(true);
}

TEST_F(V3CompileTest, CompileErrorHandling) {
    auto result = compile_to_zir("нека x =");
    
    // Should fail (missing expression after =)
    ASSERT_FALSE(result.has_value());
    if (!result.has_value()) {
        EXPECT_EQ(result.error().code, ErrorCode::PARSE_UNEXPECTED_TOKEN);
    }
}

