/**
 * ЖАР C++ Core v2 - ZIR Implementation
 */

#include "zir.h"
#include <cstring>
#include <algorithm>

namespace zhar {
namespace ir {

// Chunk implementation
void Chunk::emit_byte(uint8_t byte, uint32_t line) {
    code.push_back(byte);
    lines.push_back(line);
}

void Chunk::emit_opcode(ZirOp op, uint32_t line) {
    emit_byte(static_cast<uint8_t>(op), line);
}

void Chunk::emit_opcode_with_byte(ZirOp op, uint8_t byte, uint32_t line) {
    emit_opcode(op, line);
    emit_byte(byte, line);
}

void Chunk::emit_opcode_with_uint16(ZirOp op, uint16_t value, uint32_t line) {
    emit_opcode(op, line);
    emit_byte(static_cast<uint8_t>(value & 0xFF), line);
    emit_byte(static_cast<uint8_t>((value >> 8) & 0xFF), line);
}

void Chunk::emit_opcode_with_uint32(ZirOp op, uint32_t value, uint32_t line) {
    emit_opcode(op, line);
    emit_byte(static_cast<uint8_t>(value & 0xFF), line);
    emit_byte(static_cast<uint8_t>((value >> 8) & 0xFF), line);
    emit_byte(static_cast<uint8_t>((value >> 16) & 0xFF), line);
    emit_byte(static_cast<uint8_t>((value >> 24) & 0xFF), line);
}

uint32_t Chunk::add_constant_number(double value) {
    numbers.push_back(value);
    return static_cast<uint32_t>(numbers.size() - 1);
}

uint32_t Chunk::add_constant_string(const std::string& value) {
    strings.push_back(value);
    // Return index offset by numbers size
    return static_cast<uint32_t>(numbers.size() + strings.size() - 1);
}

uint32_t Chunk::add_constant_boolean(bool value) {
    booleans.push_back(value);
    // Return index offset by numbers + strings size
    return static_cast<uint32_t>(numbers.size() + strings.size() + booleans.size() - 1);
}

uint32_t Chunk::add_name(const std::string& name) {
    auto it = std::find(names.begin(), names.end(), name);
    if (it != names.end()) {
        return static_cast<uint32_t>(std::distance(names.begin(), it));
    }
    names.push_back(name);
    return static_cast<uint32_t>(names.size() - 1);
}

uint8_t Chunk::read_byte(size_t offset) const {
    if (offset >= code.size()) return 0;
    return code[offset];
}

uint16_t Chunk::read_uint16(size_t offset) const {
    if (offset + 1 >= code.size()) return 0;
    return static_cast<uint16_t>(code[offset]) |
           (static_cast<uint16_t>(code[offset + 1]) << 8);
}

uint32_t Chunk::read_uint32(size_t offset) const {
    if (offset + 3 >= code.size()) return 0;
    return static_cast<uint32_t>(code[offset]) |
           (static_cast<uint32_t>(code[offset + 1]) << 8) |
           (static_cast<uint32_t>(code[offset + 2]) << 16) |
           (static_cast<uint32_t>(code[offset + 3]) << 24);
}

ZirOp Chunk::read_opcode(size_t offset) const {
    if (offset >= code.size()) return ZirOp::HALT;
    return static_cast<ZirOp>(code[offset]);
}

void Chunk::clear() {
    code.clear();
    numbers.clear();
    strings.clear();
    booleans.clear();
    names.clear();
    lines.clear();
}

// ZIR Program serialization
// Планирано за v2.3.0: пълна имплементация на binary и JSON serialization
// Това ще позволи запазване и зареждане на компилиран код
std::vector<uint8_t> ZirProgram::serialize_binary() const {
    // Планирано за v2.3.0: binary формат за ZIR програми
    // Ще включва: header, instructions, constants, metadata
    return {};
}

std::string ZirProgram::serialize_json() const {
    // Планирано за v2.3.0: JSON формат за ZIR програми
    // Ще бъде полезно за debugging и инструменти за анализ
    return "{}";
}

ZirProgram ZirProgram::deserialize_binary(const std::vector<uint8_t>& data) {
    // Планирано за v2.3.0: десериализация от binary формат
    // Ще включва валидация на формат и версия
    return ZirProgram();
}

ZirProgram ZirProgram::deserialize_json(const std::string& json) {
    // Планирано за v2.3.0: десериализация от JSON формат
    // Ще бъде полезно за инструменти и debugging
    return ZirProgram();
}

bool ZirProgram::validate_binary_format(const std::vector<uint8_t>& data) {
    if (data.size() < 4) return false;
    // Check magic
    return data[0] == 0x5A && data[1] == 0x49 && data[2] == 0x52 && data[3] == 0x00;
}

} // namespace ir
} // namespace zhar


