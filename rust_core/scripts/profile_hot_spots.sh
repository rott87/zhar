#!/bin/bash
# Скрипт за профилиране и идентифициране на горещи места

set -e

cd "$(dirname "$0")/.."

echo "=========================================="
echo "ЖАР Rust Core - Профилиране на Горещи Места"
echo "=========================================="
echo ""

# Проверка за инструменти
echo "Проверка на инструменти..."

if ! command -v cargo-flamegraph &> /dev/null; then
    echo "⚠️  cargo-flamegraph не е инсталиран"
    echo "   Инсталирай с: cargo install flamegraph"
    echo ""
fi

if ! command -v perf &> /dev/null; then
    echo "⚠️  perf не е инсталиран"
    echo "   Fedora: sudo dnf install perf"
    echo "   Ubuntu: sudo apt install linux-perf"
    echo ""
fi

# Създаване на директории
mkdir -p benchmarks/profiles
mkdir -p benchmarks/flamegraphs

echo "Стартиране на профилиране..."
echo ""

# Flamegraph
if command -v cargo-flamegraph &> /dev/null; then
    echo "1. Генериране на flamegraph..."
    echo "   Benchmark: real_world_scenarios"
    
    cargo flamegraph \
        --bench real_world_scenarios \
        --output benchmarks/flamegraphs/flamegraph_real_world.svg \
        --deterministic \
        --min-width 2 || {
        echo "⚠️  Flamegraph не успя. Провери дали имаш права за perf."
        echo "   Може да се нуждаеш от: sudo sysctl kernel.perf_event_paranoid=-1"
    }
    
    echo "   ✅ Flamegraph: benchmarks/flamegraphs/flamegraph_real_world.svg"
    echo ""
else
    echo "⏭️  Пропускане на flamegraph (не е инсталиран)"
    echo ""
fi

# Perf record
if command -v perf &> /dev/null; then
    echo "2. Записване на perf данни..."
    echo "   Benchmark: real_world_scenarios"
    
    perf record \
        --call-graph dwarf \
        --output benchmarks/profiles/perf_real_world.data \
        cargo bench --bench real_world_scenarios -- --test || {
        echo "⚠️  Perf record не успя. Провери правата."
    }
    
    echo "   ✅ Perf data: benchmarks/profiles/perf_real_world.data"
    echo ""
    
    # Perf report
    echo "3. Генериране на perf report..."
    perf report \
        --input benchmarks/profiles/perf_real_world.data \
        --stdio > benchmarks/profiles/perf_report.txt 2>&1 || true
    
    echo "   ✅ Perf report: benchmarks/profiles/perf_report.txt"
    echo ""
    
    # Perf report (TUI)
    echo "4. Интерактивен perf report (TUI)..."
    echo "   За да отвориш TUI: perf report --input benchmarks/profiles/perf_real_world.data --tui"
    echo ""
else
    echo "⏭️  Пропускане на perf (не е инсталиран)"
    echo ""
fi

# Benchmark с метрики
echo "5. Benchmark с детайлни метрики..."
cargo bench --bench real_world_scenarios \
    -- --output-format json > benchmarks/profiles/benchmark_results.json 2>&1 || true

echo "   ✅ Benchmark results: benchmarks/profiles/benchmark_results.json"
echo ""

# Анализ на резултатите
echo "=========================================="
echo "Анализ на резултатите:"
echo "=========================================="
echo ""

if [ -f "benchmarks/flamegraphs/flamegraph_real_world.svg" ]; then
    echo "✅ Flamegraph: benchmarks/flamegraphs/flamegraph_real_world.svg"
    echo "   Отвори в браузър за визуализация"
    echo ""
fi

if [ -f "benchmarks/profiles/perf_report.txt" ]; then
    echo "✅ Perf report: benchmarks/profiles/perf_report.txt"
    echo "   Топ 10 функции:"
    head -30 benchmarks/profiles/perf_report.txt | grep -E "^[[:space:]]*[0-9]" | head -10 || echo "   (Не са намерени данни)"
    echo ""
fi

echo "=========================================="
echo "Следващи стъпки:"
echo "=========================================="
echo "1. Отвори flamegraph.svg в браузър"
echo "2. Провери perf_report.txt за топ функции"
echo "3. Създай docs/HOT_SPOTS_IDENTIFIED.md с резултатите"
echo "4. Оптимизирай идентифицираните горещи места"
echo ""

