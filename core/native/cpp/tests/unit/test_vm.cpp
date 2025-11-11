/**
 * Unit tests for VM (GoogleTest)
 */

#include <gtest/gtest.h>
#include "../../backend/vm/vm.h"
#include "../../ir/zir/zir.h"
#include <memory>

using namespace zhar::backend;
using namespace zhar::ir;

class VMTest : public ::testing::Test {
protected:
    void SetUp() override {
        vm = std::make_unique<VM>();
    }
    
    std::unique_ptr<VM> vm;
};

TEST_F(VMTest, ExecuteSimpleProgram) {
    Chunk chunk;
    chunk.emit_opcode(ZirOp::PUSH_NUMBER);
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, 0);
    chunk.add_constant_number(42.0);
    chunk.emit_opcode(ZirOp::PRINT);
    chunk.emit_opcode(ZirOp::HALT);
    
    ZirProgram program;
    program.main_chunk = chunk;
    
    // Should execute without errors
    EXPECT_NO_THROW(vm->execute(program));
}

TEST_F(VMTest, ArithmeticOperations) {
    Chunk chunk;
    // Push 10
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, 0);
    chunk.add_constant_number(10.0);
    // Push 5
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, 1);
    chunk.add_constant_number(5.0);
    // Add
    chunk.emit_opcode(ZirOp::ADD);
    // Result should be 15
    chunk.emit_opcode(ZirOp::HALT);
    
    ZirProgram program;
    program.main_chunk = chunk;
    
    vm->execute(program);
    auto result = vm->pop();
    EXPECT_EQ(result.type, Value::NUMBER);
    EXPECT_DOUBLE_EQ(result.as_number(), 15.0);
}

TEST_F(VMTest, VariableStorage) {
    Chunk chunk;
    uint32_t var_index = chunk.add_name("x");
    
    // Store 42 in x
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, 0);
    chunk.add_constant_number(42.0);
    chunk.emit_opcode_with_uint32(ZirOp::STORE_VAR, var_index);
    
    // Load x
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_VAR, var_index);
    chunk.emit_opcode(ZirOp::HALT);
    
    ZirProgram program;
    program.main_chunk = chunk;
    
    vm->execute(program);
    auto result = vm->pop();
    EXPECT_EQ(result.type, Value::NUMBER);
    EXPECT_DOUBLE_EQ(result.as_number(), 42.0);
}

TEST_F(VMTest, DivisionByZero) {
    Chunk chunk;
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, 0);
    chunk.add_constant_number(10.0);
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, 1);
    chunk.add_constant_number(0.0);
    chunk.emit_opcode(ZirOp::DIV);
    chunk.emit_opcode(ZirOp::HALT);
    
    ZirProgram program;
    program.main_chunk = chunk;
    
    // Should handle division by zero gracefully
    EXPECT_NO_THROW(vm->execute(program));
}


