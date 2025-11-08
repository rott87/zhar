#include "zhar_bytecode.h"
#include <iostream>
#include <sstream>
#include <iomanip>

namespace zhar {

// Opcode name mapping
std::string opcode_name(OpCode op) {
    switch (op) {
        case OpCode::LOAD_CONST:      return "LOAD_CONST";
        case OpCode::LOAD_NAME:       return "LOAD_NAME";
        case OpCode::STORE_NAME:      return "STORE_NAME";
        case OpCode::BINARY_ADD:      return "BINARY_ADD";
        case OpCode::BINARY_SUB:      return "BINARY_SUB";
        case OpCode::BINARY_MUL:      return "BINARY_MUL";
        case OpCode::BINARY_DIV:      return "BINARY_DIV";
        case OpCode::BINARY_MOD:      return "BINARY_MOD";
        case OpCode::BINARY_POW:      return "BINARY_POW";
        case OpCode::COMPARE_OP:      return "COMPARE_OP";
        case OpCode::UNARY_NOT:       return "UNARY_NOT";
        case OpCode::UNARY_MINUS:     return "UNARY_MINUS";
        case OpCode::JUMP:            return "JUMP";
        case OpCode::JUMP_IF_FALSE:   return "JUMP_IF_FALSE";
        case OpCode::JUMP_IF_TRUE:    return "JUMP_IF_TRUE";
        case OpCode::MAKE_FUNCTION:   return "MAKE_FUNCTION";
        case OpCode::CALL:            return "CALL";
        case OpCode::RETURN:          return "RETURN";
        case OpCode::BINARY_SUBSCR:   return "BINARY_SUBSCR";
        case OpCode::SLICE_SUBSCR:    return "SLICE_SUBSCR";
        case OpCode::BUILD_LIST:      return "BUILD_LIST";
        case OpCode::BUILD_DICT:      return "BUILD_DICT";
        case OpCode::GET_ITER:        return "GET_ITER";
        case OpCode::FOR_ITER:        return "FOR_ITER";
        case OpCode::DUP_TOP:         return "DUP_TOP";
        case OpCode::POP_TOP:         return "POP_TOP";
        case OpCode::PRINT:           return "PRINT";
        case OpCode::NOP:             return "NOP";
        default:                      return "UNKNOWN";
    }
}

std::string compare_op_name(CompareOp op) {
    switch (op) {
        case CompareOp::EQ: return "==";
        case CompareOp::NE: return "!=";
        case CompareOp::LT: return "<";
        case CompareOp::LE: return "<=";
        case CompareOp::GT: return ">";
        case CompareOp::GE: return ">=";
        default:            return "?";
    }
}

CompareOp string_to_compare_op(const std::string& op_str) {
    if (op_str == "==") return CompareOp::EQ;
    if (op_str == "!=") return CompareOp::NE;
    if (op_str == "<")  return CompareOp::LT;
    if (op_str == "<=") return CompareOp::LE;
    if (op_str == ">")  return CompareOp::GT;
    if (op_str == ">=") return CompareOp::GE;
    throw ZharRuntimeError("Unknown comparison operator: " + op_str);
}

// Code class methods
std::string Code::disassemble() const {
    std::ostringstream oss;
    
    oss << "Code object: " << name_ << "\n";
    oss << "Constants (" << constants_.size() << "):\n";
    for (size_t i = 0; i < constants_.size(); ++i) {
        oss << "  " << std::setw(3) << i << ": " << to_string(constants_[i]) << "\n";
    }
    
    oss << "Names (" << names_.size() << "):\n";
    for (size_t i = 0; i < names_.size(); ++i) {
        oss << "  " << std::setw(3) << i << ": " << names_[i] << "\n";
    }
    
    if (!arg_names_.empty()) {
        oss << "Arguments: ";
        for (size_t i = 0; i < arg_names_.size(); ++i) {
            if (i > 0) oss << ", ";
            oss << arg_names_[i];
        }
        oss << "\n";
    }
    
    oss << "Instructions (" << instructions_.size() << "):\n";
    for (size_t i = 0; i < instructions_.size(); ++i) {
        const auto& instr = instructions_[i];
        oss << "  " << std::setw(3) << i << ": " << std::setw(15) << opcode_name(instr.op);
        
        if (instr.has_arg()) {
            int32_t arg = instr.get_arg();
            oss << " " << std::setw(6) << arg;
            
            // Add helpful annotations
            switch (instr.op) {
                case OpCode::LOAD_CONST:
                    if (arg >= 0 && arg < static_cast<int32_t>(constants_.size())) {
                        oss << " (" << to_string(constants_[arg]) << ")";
                    }
                    break;
                case OpCode::LOAD_NAME:
                case OpCode::STORE_NAME:
                    if (arg >= 0 && arg < static_cast<int32_t>(names_.size())) {
                        oss << " (" << names_[arg] << ")";
                    }
                    break;
                case OpCode::COMPARE_OP:
                    // Assume arg represents CompareOp enum value
                    if (arg >= 0 && arg < 6) {
                        oss << " (" << compare_op_name(static_cast<CompareOp>(arg)) << ")";
                    }
                    break;
                case OpCode::JUMP:
                case OpCode::JUMP_IF_FALSE:
                case OpCode::JUMP_IF_TRUE:
                case OpCode::FOR_ITER:
                    oss << " (to " << arg << ")";
                    break;
                default:
                    break;
            }
        }
        oss << "\n";
    }
    
    return oss.str();
}

void Code::print_disassembly() const {
    std::cout << disassemble() << std::endl;
}

} // namespace zhar