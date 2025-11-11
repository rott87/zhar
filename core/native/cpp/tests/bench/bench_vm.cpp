/**
 * Benchmarks for VM (Google Benchmark)
 */

#ifdef ZHAR_ENABLE_BENCHMARKS
#include <benchmark/benchmark.h>
#include "../../backend/vm/vm.h"
#include "../../ir/zir/zir.h"
#include <memory>

using namespace zhar::backend;
using namespace zhar::ir;

static void BM_VM_Execute(benchmark::State& state) {
    Chunk chunk;
    for (int i = 0; i < state.range(0); ++i) {
        uint32_t idx = chunk.add_constant_number(static_cast<double>(i));
        chunk.emit_opcode_with_uint32(ZirOp::LOAD_CONST, idx);
    }
    chunk.emit_opcode(ZirOp::HALT);
    
    ZirProgram program;
    program.main_chunk = chunk;
    
    for (auto _ : state) {
        VM vm;
        vm.execute(program);
    }
    
    state.SetComplexityN(state.range(0));
}
BENCHMARK(BM_VM_Execute)->Range(8, 8<<8)->Complexity();

BENCHMARK_MAIN();
#else
int main() {
    return 0;  // Benchmarks disabled
}
#endif


