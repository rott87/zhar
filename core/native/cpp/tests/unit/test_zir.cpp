/**
 * Unit tests for ZIR (GoogleTest)
 */

#include <gtest/gtest.h>
#include "../../ir/zir/zir.h"
#include "../../ir/zir/serialization.h"

using namespace zhar::ir;

class ZirTest : public ::testing::Test {
protected:
    void SetUp() override {}
};

TEST_F(ZirTest, ChunkEmitInstructions) {
    Chunk chunk;
    
    chunk.emit_opcode(ZirOp::PUSH_NUMBER);
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, 0);
    chunk.emit_opcode(ZirOp::ADD);
    
    EXPECT_EQ(chunk.size(), 6);  // 1 + 1 + 4 + 1
}

TEST_F(ZirTest, ChunkConstants) {
    Chunk chunk;
    
    uint32_t idx1 = chunk.add_constant_number(10.0);
    uint32_t idx2 = chunk.add_constant_string("hello");
    uint32_t idx3 = chunk.add_constant_boolean(true);
    
    EXPECT_EQ(idx1, 0);
    EXPECT_EQ(idx2, 0);
    EXPECT_EQ(idx3, 0);
    EXPECT_EQ(chunk.numbers.size(), 1);
    EXPECT_EQ(chunk.strings.size(), 1);
    EXPECT_EQ(chunk.booleans.size(), 1);
}

TEST_F(ZirTest, SerializeDeserialize) {
    Chunk chunk;
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, 0);
    chunk.add_constant_number(42.0);
    chunk.emit_opcode(ZirOp::HALT);
    
    ZirProgram program;
    program.main_chunk = chunk;
    
    auto binary = program.serialize_binary();
    ASSERT_FALSE(binary.empty());
    
    auto deserialized = ZirProgram::deserialize_binary(binary);
    EXPECT_EQ(deserialized.main_chunk.code.size(), program.main_chunk.code.size());
}

TEST_F(ZirTest, ValidateBinaryFormat) {
    Chunk chunk;
    chunk.emit_opcode(ZirOp::HALT);
    
    ZirProgram program;
    program.main_chunk = chunk;
    
    auto binary = program.serialize_binary();
    EXPECT_TRUE(ZirProgram::validate_binary_format(binary));
}

TEST_F(ZirTest, InvalidBinaryFormat) {
    std::vector<uint8_t> invalid = {0x00, 0x00, 0x00, 0x00};
    EXPECT_FALSE(ZirProgram::validate_binary_format(invalid));
}


