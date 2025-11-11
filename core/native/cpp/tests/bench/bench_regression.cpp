/**
 * Regression benchmarks for C++ Core v3
 * 
 * Minimal "traffic light" benchmarks for performance regression testing.
 * These benchmarks are designed to be fast and stable for CI/CD.
 */

#ifdef ZHAR_ENABLE_BENCHMARKS
#include <benchmark/benchmark.h>
#include "../../frontend/lexer/token.h"
#include "../../frontend/parser/parser.h"
#include "../../backend/vm/vm.h"
#include "../../ir/zir/zir.h"
#include "../../v3/include/zhar/v3/compiler.h"
#include <string>
#include <memory>

using namespace zhar::frontend;
using namespace zhar::backend;
using namespace zhar::ir;
using namespace zhar::v3;

// ============================================================================
// Lexer regression benchmarks
// ============================================================================

static void BM_Lexer_SimpleProgram(benchmark::State& state) {
    std::string source = "нека x = 10\nнека y = 20\nнека сума = x + y";
    
    for (auto _ : state) {
        Lexer lexer(source);
        auto tokens = lexer.tokenize();
        benchmark::DoNotOptimize(tokens);
    }
}
BENCHMARK(BM_Lexer_SimpleProgram);

static void BM_Lexer_UnicodeIdentifiers(benchmark::State& state) {
    std::string source = "нека променлива = 42\nнека резултат = променлива * 2";
    
    for (auto _ : state) {
        Lexer lexer(source);
        auto tokens = lexer.tokenize();
        benchmark::DoNotOptimize(tokens);
    }
}
BENCHMARK(BM_Lexer_UnicodeIdentifiers);

static void BM_Lexer_PhraseKeywords(benchmark::State& state) {
    std::string source = "ако условие тогава\n  нека x = 1\nиначе_ако друго тогава\n  нека x = 2\nкрай";
    
    for (auto _ : state) {
        Lexer lexer(source);
        auto tokens = lexer.tokenize();
        benchmark::DoNotOptimize(tokens);
    }
}
BENCHMARK(BM_Lexer_PhraseKeywords);

// ============================================================================
// Parser regression benchmarks
// ============================================================================

static void BM_Parser_SimpleExpressions(benchmark::State& state) {
    std::string source = "1 + 2 * 3";
    
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    for (auto _ : state) {
        Parser parser(tokens);
        auto program = parser.parse();
        benchmark::DoNotOptimize(program);
    }
}
BENCHMARK(BM_Parser_SimpleExpressions);

static void BM_Parser_LetStatements(benchmark::State& state) {
    std::string source;
    for (int i = 0; i < 10; ++i) {
        source += "нека x" + std::to_string(i) + " = " + std::to_string(i) + "\n";
    }
    
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    for (auto _ : state) {
        Parser parser(tokens);
        auto program = parser.parse();
        benchmark::DoNotOptimize(program);
    }
}
BENCHMARK(BM_Parser_LetStatements);

static void BM_Parser_IfElse(benchmark::State& state) {
    std::string source = "ако x < y тогава\n  нека резултат = x\nиначе\n  нека резултат = y\nкрай";
    
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    for (auto _ : state) {
        Parser parser(tokens);
        auto program = parser.parse();
        benchmark::DoNotOptimize(program);
    }
}
BENCHMARK(BM_Parser_IfElse);

// ============================================================================
// Compiler (lex + parse) regression benchmarks
// ============================================================================

static void BM_Compiler_SimpleProgram(benchmark::State& state) {
    std::string source = "нека x = 10\nнека y = 20\nнека сума = x + y";
    
    for (auto _ : state) {
        Compiler compiler;
        auto result = compiler.compile(source);
        benchmark::DoNotOptimize(result);
    }
}
BENCHMARK(BM_Compiler_SimpleProgram);

static void BM_Compiler_Arithmetic(benchmark::State& state) {
    std::string source = "нека a = 10\nнека b = 20\nнека c = (a + b) * 2 - 5";
    
    for (auto _ : state) {
        Compiler compiler;
        auto result = compiler.compile(source);
        benchmark::DoNotOptimize(result);
    }
}
BENCHMARK(BM_Compiler_Arithmetic);

// ============================================================================
// VM regression benchmarks
// ============================================================================

static void BM_VM_SimpleExecution(benchmark::State& state) {
    Chunk chunk;
    uint32_t idx1 = chunk.add_constant_number(10.0);
    uint32_t idx2 = chunk.add_constant_number(20.0);
    
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, idx1);
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, idx2);
    chunk.emit_opcode(ZirOp::ADD);
    chunk.emit_opcode(ZirOp::HALT);
    
    ZirProgram program;
    program.main_chunk = chunk;
    
    for (auto _ : state) {
        VM vm;
        vm.execute(program);
    }
}
BENCHMARK(BM_VM_SimpleExecution);

static void BM_VM_LoadStore(benchmark::State& state) {
    Chunk chunk;
    uint32_t const_idx = chunk.add_constant_number(42.0);
    uint32_t var_idx = chunk.add_name("x");
    
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, const_idx);
    chunk.emit_opcode_with_uint32(ZirOp::STORE_VAR, var_idx);
    chunk.emit_opcode_with_uint32(ZirOp::LOAD_VAR, var_idx);
    chunk.emit_opcode(ZirOp::HALT);
    
    ZirProgram program;
    program.main_chunk = chunk;
    
    for (auto _ : state) {
        VM vm;
        vm.execute(program);
    }
}
BENCHMARK(BM_VM_LoadStore);

// ============================================================================
// End-to-end regression benchmarks
// ============================================================================

static void BM_EndToEnd_CompileAndExecute(benchmark::State& state) {
    std::string source = "нека x = 10\nнека y = 20\nнека сума = x + y";
    
    for (auto _ : state) {
        Compiler compiler;
        auto result = compiler.compile(source);
        
        if (result.has_value()) {
            VM vm;
            vm.execute(result.value());
        }
    }
}
BENCHMARK(BM_EndToEnd_CompileAndExecute);

BENCHMARK_MAIN();
#else
int main() {
    return 0;  // Benchmarks disabled
}
#endif

