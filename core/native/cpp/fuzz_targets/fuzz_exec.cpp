/**
 * libFuzzer target for exec()
 */

#ifdef __AFL_COMPILER
#include <afl-fuzz.h>
#endif

#ifdef __cplusplus
extern "C" {
#endif

// Fuzzer entry point
extern "C" int LLVMFuzzerTestOneInput(const uint8_t* data, size_t size) {
    if (size == 0 || size > 10000) {
        return 0;
    }
    
    // Try to deserialize and execute ZIR
    // This will be implemented when VM is ready
    // std::vector<uint8_t> zir_data(data, data + size);
    // auto program = zhar::ir::ZirProgram::deserialize_binary(zir_data);
    // if (program) {
    //     zhar::backend::VM vm;
    //     vm.execute(program);
    // }
    
    return 0;  // Non-zero return indicates error
}

#ifdef __cplusplus
}
#endif


