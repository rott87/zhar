/**
 * ЖАР C++ Core v3 - C ABI Implementation
 */

#include "c_abi_v3.h"
#include "../v3/include/zhar/v3/compiler.h"
#include "../ir/zir/serialization.h"
#include "../backend/vm/vm.h"
#include <memory>
#include <cstring>
#include <vector>
#include <string>

// Opaque handle implementations
struct ZharV3Compiler {
    zhar::v3::Compiler compiler;
};

struct ZharV3ZirProgram {
    zhar::ir::ZirProgram zir;
};

struct ZharV3ResultImpl {
    ZharV3Result result;
    std::unique_ptr<zhar::ir::ZirProgram> zir_program;
    std::string error_message;
};

extern "C" {

ZharV3CompilerHandle zhar_v3_compiler_create(void) {
    try {
        return new ZharV3Compiler();
    } catch (...) {
        return nullptr;
    }
}

void zhar_v3_compiler_destroy(ZharV3CompilerHandle compiler) {
    if (compiler) {
        delete compiler;
    }
}

ZharV3ResultHandle zhar_v3_compile_to_zir(ZharV3CompilerHandle compiler, const char* source) {
    if (!compiler || !source) {
        return nullptr;
    }
    
    try {
        auto result = compiler->compiler.compile(std::string(source));
        
        auto* handle = new ZharV3ResultImpl();
        
        if (result.has_value()) {
            handle->result.success = 1;
            handle->zir_program = std::make_unique<zhar::ir::ZirProgram>(result.value());
            handle->result.zir_program = reinterpret_cast<ZharV3ZirProgramHandle>(handle->zir_program.get());
        } else {
            handle->result.success = 0;
            auto error = result.error();
            handle->result.error.code = static_cast<uint32_t>(error.code);
            handle->result.error.start_line = error.range.start_line;
            handle->result.error.start_col = error.range.start_col;
            handle->result.error.end_line = error.range.end_line;
            handle->result.error.end_col = error.range.end_col;
            handle->error_message = error.message;
            handle->result.error.message = handle->error_message.c_str();
            handle->result.error.note_count = 0;
            handle->result.error.note_messages = nullptr;
        }
        
        return handle;
    } catch (...) {
        return nullptr;
    }
}

void zhar_v3_result_destroy(ZharV3ResultHandle result) {
    if (result) {
        auto* impl = static_cast<ZharV3ResultImpl*>(result);
        delete impl;
    }
}

ZharV3Result zhar_v3_result_get(ZharV3ResultHandle result) {
    ZharV3Result res = {};
    if (result) {
        auto* impl = static_cast<ZharV3ResultImpl*>(result);
        res = impl->result;
    }
    return res;
}

void zhar_v3_zir_program_destroy(ZharV3ZirProgramHandle program) {
    // Program се управлява от Result handle
    // Това е placeholder
}

size_t zhar_v3_zir_serialize(ZharV3ZirProgramHandle program, uint8_t* buffer, size_t buffer_size) {
    if (!program || !buffer) {
        return 0;
    }
    
    try {
        auto binary = program->zir.serialize_binary();
        if (binary.size() > buffer_size) {
            return 0;
        }
        
        std::memcpy(buffer, binary.data(), binary.size());
        return binary.size();
    } catch (...) {
        return 0;
    }
}

ZharV3ZirProgramHandle zhar_v3_zir_deserialize(const uint8_t* data, size_t data_size) {
    if (!data || data_size == 0) {
        return nullptr;
    }
    
    try {
        std::vector<uint8_t> binary(data, data + data_size);
        auto zir = zhar::ir::ZirProgram::deserialize_binary(binary);
        
        auto* handle = new ZharV3ZirProgram();
        handle->zir = zir;
        return handle;
    } catch (...) {
        return nullptr;
    }
}

int zhar_v3_zir_validate_format(const uint8_t* data, size_t data_size) {
    if (!data || data_size == 0) {
        return 0;
    }
    
    std::vector<uint8_t> binary(data, data + data_size);
    return zhar::ir::ZirProgram::validate_binary_format(binary) ? 1 : 0;
}

int zhar_v3_zir_execute(ZharV3ZirProgramHandle program) {
    if (!program) {
        return -1;
    }
    
    try {
        zhar::backend::VM vm;
        vm.execute(program->zir);
        return 0;
    } catch (...) {
        return -1;
    }
}

const char* zhar_v3_version(void) {
    return "3.0.0";
}

} // extern "C"

