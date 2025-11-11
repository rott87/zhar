/**
 * ЖАР C++ Core v2 - ZIR (ЖАР Intermediate Representation)
 * 
 * Вътрешно: компактни опкодове + таблици (Chunk)
 * Външно: сериализация чрез zhar_v3_zir_serialize(); форматът е стабилен за интероп (Rust/Go могат да го четат)
 */

#ifndef ZHAR_ZIR_H
#define ZHAR_ZIR_H

#include <cstdint>
#include <string>
#include <vector>
#include <memory>
#include <variant>

namespace zhar {
namespace ir {

// ZIR Instruction kinds (компактни опкодове)
enum class ZirOp : uint8_t {
    // Stack operations (0x00-0x0F)
    PUSH_NUMBER = 0x01,
    PUSH_STRING = 0x02,
    PUSH_BOOLEAN = 0x03,
    PUSH_NULL = 0x04,
    
    // Variable operations (0x10-0x1F)
    LOAD_VAR = 0x10,
    STORE_VAR = 0x11,
    LOAD_CONST = 0x12,  // Load from constants table
    
    // Arithmetic (0x20-0x2F)
    ADD = 0x20,
    SUB = 0x21,
    MUL = 0x22,
    DIV = 0x23,
    MOD = 0x24,
    
    // Comparison (0x30-0x3F)
    EQ = 0x30,
    NE = 0x31,
    LT = 0x32,
    LE = 0x33,
    GT = 0x34,
    GE = 0x35,
    
    // Logical (0x40-0x4F)
    AND = 0x40,
    OR = 0x41,
    NOT = 0x42,
    
    // Control flow (0x50-0x5F)
    JUMP = 0x50,
    JUMP_IF_FALSE = 0x51,
    JUMP_IF_TRUE = 0x52,
    CALL = 0x53,
    RETURN = 0x54,
    
    // Builtins (0x60-0x6F)
    PRINT = 0x60,
    
    // Special (0xF0-0xFF)
    HALT = 0xFF
};

// Value types for constants table
enum class ValueType : uint8_t {
    NUMBER = 0x01,
    STRING = 0x02,
    BOOLEAN = 0x03,
    NULL_VAL = 0x04
};

// Export for shared library
#ifdef _WIN32
    #define ZHAR_EXPORT __declspec(dllexport)
#else
    #define ZHAR_EXPORT __attribute__((visibility("default")))
#endif

// Chunk - компактно представяне с опкодове + таблици
class ZHAR_EXPORT Chunk {
public:
    // Компактни опкодове (uint8_t за всяка инструкция)
    std::vector<uint8_t> code;
    
    // Таблици (индексирани)
    std::vector<double> numbers;      // Number constants pool
    std::vector<std::string> strings; // String constants pool
    std::vector<bool> booleans;       // Boolean constants pool
    std::vector<std::string> names;   // Variable/function names
    
    // Line information (за debugging, опционално)
    std::vector<uint32_t> lines;      // Line number per instruction
    
    Chunk() = default;
    
    // Добавяне на инструкции
    void emit_byte(uint8_t byte, uint32_t line = 0);
    void emit_opcode(ZirOp op, uint32_t line = 0);
    void emit_opcode_with_byte(ZirOp op, uint8_t byte, uint32_t line = 0);
    void emit_opcode_with_uint16(ZirOp op, uint16_t value, uint32_t line = 0);
    void emit_opcode_with_uint32(ZirOp op, uint32_t value, uint32_t line = 0);
    
    // Добавяне в таблиците
    uint32_t add_constant_number(double value);
    uint32_t add_constant_string(const std::string& value);
    uint32_t add_constant_boolean(bool value);
    uint32_t add_name(const std::string& name);
    
    // Четене
    uint8_t read_byte(size_t offset) const;
    uint16_t read_uint16(size_t offset) const;
    uint32_t read_uint32(size_t offset) const;
    ZirOp read_opcode(size_t offset) const;
    
    // Размер
    size_t size() const { return code.size(); }
    void clear();
};

// ZIR Program (може да съдържа множество chunks за функции)
class ZirProgram {
public:
    Chunk main_chunk;  // Main program chunk
    
    // Може да има и function chunks в бъдеще
    // std::vector<std::pair<std::string, Chunk>> functions;
    
    ZirProgram() = default;
    
    // Serialization (стабилен binary формат)
    std::vector<uint8_t> serialize_binary() const;
    std::string serialize_json() const;  // За debugging
    
    // Deserialization
    static ZirProgram deserialize_binary(const std::vector<uint8_t>& data);
    static ZirProgram deserialize_json(const std::string& json);
    
    // Статичен метод за валидация на формат
    static bool validate_binary_format(const std::vector<uint8_t>& data);
};

// Binary format specification:
// 
// Header (16 bytes):
//   [0-3]   Magic: "ZIR\0" (0x5A 0x49 0x52 0x00)
//   [4-5]   Version: uint16_t (v3 = 3)
//   [6-7]   Flags: uint16_t (reserved)
//   [8-11]  Code size: uint32_t (bytes)
//   [12-15] Total size: uint32_t (total file size)
//
// Code section:
//   [16...] Code bytes (variable length)
//
// Tables section (after code):
//   Numbers table:
//     [0-3]   Count: uint32_t
//     [4...]  Numbers: double[] (8 bytes each)
//   Strings table:
//     [0-3]   Count: uint32_t
//     [4...]  Strings: (length:uint32_t, utf8_bytes[])
//   Booleans table:
//     [0-3]   Count: uint32_t
//     [4...]  Booleans: uint8_t[] (1 byte each, 0=false, 1=true)
//   Names table:
//     [0-3]   Count: uint32_t
//     [4...]  Names: (length:uint32_t, utf8_bytes[])
//
// All integers are little-endian
// All strings are UTF-8 encoded

} // namespace ir
} // namespace zhar

#endif // ZHAR_ZIR_H
