/**
 * ЖАР C++ Core v2 - ZIR Serialization
 * 
 * Стабилен binary формат за interop с Rust/Go
 */

#ifndef ZHAR_ZIR_SERIALIZATION_H
#define ZHAR_ZIR_SERIALIZATION_H

#include "zir.h"
#include <cstdint>
#include <vector>
#include <string>

namespace zhar {
namespace ir {

// Binary format constants
namespace BinaryFormat {
    constexpr uint32_t MAGIC = 0x0052495A;  // "ZIR\0" in little-endian
    constexpr uint16_t VERSION_V3 = 3;
    constexpr size_t HEADER_SIZE = 16;
    
    // Section offsets
    constexpr size_t MAGIC_OFFSET = 0;
    constexpr size_t VERSION_OFFSET = 4;
    constexpr size_t FLAGS_OFFSET = 6;
    constexpr size_t CODE_SIZE_OFFSET = 8;
    constexpr size_t TOTAL_SIZE_OFFSET = 12;
}

// Serialization result
struct SerializeResult {
    std::vector<uint8_t> data;
    bool success;
    std::string error_message;
    
    SerializeResult() : success(false) {}
    SerializeResult(const std::vector<uint8_t>& d) : data(d), success(true) {}
    SerializeResult(const std::string& err) : success(false), error_message(err) {}
};

// Deserialization result
struct DeserializeResult {
    ZirProgram program;
    bool success;
    std::string error_message;
    
    DeserializeResult() : success(false) {}
    DeserializeResult(const ZirProgram& p) : program(p), success(true) {}
    DeserializeResult(const std::string& err) : success(false), error_message(err) {}
};

// Serialization functions
SerializeResult serialize_chunk(const Chunk& chunk);
SerializeResult serialize_program(const ZirProgram& program);

// Deserialization functions
DeserializeResult deserialize_chunk(const std::vector<uint8_t>& data);
DeserializeResult deserialize_program(const std::vector<uint8_t>& data);

// Validation
bool validate_binary_format(const std::vector<uint8_t>& data);
std::string get_format_version(const std::vector<uint8_t>& data);

// Helper functions for binary I/O
void write_uint16_le(std::vector<uint8_t>& buffer, uint16_t value);
void write_uint32_le(std::vector<uint8_t>& buffer, uint32_t value);
void write_double_le(std::vector<uint8_t>& buffer, double value);
void write_string(std::vector<uint8_t>& buffer, const std::string& str);

uint16_t read_uint16_le(const std::vector<uint8_t>& buffer, size_t& offset);
uint32_t read_uint32_le(const std::vector<uint8_t>& buffer, size_t& offset);
double read_double_le(const std::vector<uint8_t>& buffer, size_t& offset);
std::string read_string(const std::vector<uint8_t>& buffer, size_t& offset);

} // namespace ir
} // namespace zhar

#endif // ZHAR_ZIR_SERIALIZATION_H


