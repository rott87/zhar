/**
 * Benchmarks for Parser (Google Benchmark)
 */

#ifdef ZHAR_ENABLE_BENCHMARKS
#include <benchmark/benchmark.h>
#include "../../frontend/parser/parser.h"
#include "../../frontend/lexer/token.h"
#include <string>

using namespace zhar::frontend;

static void BM_Parser_Parse(benchmark::State& state) {
    std::string source;
    for (int i = 0; i < state.range(0); ++i) {
        source += "нека x" + std::to_string(i) + " = " + std::to_string(i) + "\n";
    }
    
    Lexer lexer(source);
    auto tokens = lexer.tokenize();
    
    for (auto _ : state) {
        Parser parser(tokens);
        auto program = parser.parse();
        benchmark::DoNotOptimize(program);
    }
    
    state.SetComplexityN(state.range(0));
}
BENCHMARK(BM_Parser_Parse)->Range(8, 8<<8)->Complexity();

BENCHMARK_MAIN();
#else
int main() {
    return 0;  // Benchmarks disabled
}
#endif


