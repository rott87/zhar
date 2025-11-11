/**
 * Benchmarks for Lexer (Google Benchmark)
 */

#ifdef ZHAR_ENABLE_BENCHMARKS
#include <benchmark/benchmark.h>
#include "../../frontend/lexer/token.h"
#include <string>

using namespace zhar::frontend;

static void BM_Lexer_Tokenize(benchmark::State& state) {
    std::string source(state.range(0), 'a');
    source += " = 10";
    
    for (auto _ : state) {
        Lexer lexer(source);
        auto tokens = lexer.tokenize();
        benchmark::DoNotOptimize(tokens);
    }
    
    state.SetComplexityN(state.range(0));
}
BENCHMARK(BM_Lexer_Tokenize)->Range(8, 8<<10)->Complexity();

static void BM_Lexer_TokenizeLargeProgram(benchmark::State& state) {
    std::string source = "нека x = 10\n";
    for (int i = 0; i < 100; ++i) {
        source += "нека y" + std::to_string(i) + " = " + std::to_string(i) + "\n";
    }
    
    for (auto _ : state) {
        Lexer lexer(source);
        auto tokens = lexer.tokenize();
        benchmark::DoNotOptimize(tokens);
    }
}
BENCHMARK(BM_Lexer_TokenizeLargeProgram);

BENCHMARK_MAIN();
#else
int main() {
    return 0;  // Benchmarks disabled
}
#endif


