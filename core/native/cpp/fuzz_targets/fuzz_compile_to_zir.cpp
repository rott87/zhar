/**
 * libFuzzer target for compile_to_zir()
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
    
    // Convert input to string
    std::string source(reinterpret_cast<const char*>(data), size);
    
    // Try to compile to ZIR
    // This will be implemented when compiler is ready
    // zhar::Compiler compiler;
    // auto result = compiler.compile(source);
    
    return 0;  // Non-zero return indicates error
}

#ifdef __cplusplus
}
#endif


