#!/bin/bash
# Скрипт за сравнение на benchmark резултати преди/след оптимизации

set -e

BASELINE_FILE="${1:-benchmarks/baseline.json}"
CURRENT_FILE="${2:-benchmarks/vm_results.json}"

if [ ! -f "$BASELINE_FILE" ]; then
    echo "Baseline file not found: $BASELINE_FILE"
    echo "Usage: $0 [baseline.json] [current.json]"
    exit 1
fi

if [ ! -f "$CURRENT_FILE" ]; then
    echo "Current file not found: $CURRENT_FILE"
    echo "Usage: $0 [baseline.json] [current.json]"
    exit 1
fi

echo "Comparing benchmarks..."
echo "Baseline: $BASELINE_FILE"
echo "Current:  $CURRENT_FILE"
echo ""

# Използваме jq за сравнение (ако е наличен)
if command -v jq &> /dev/null; then
    echo "Benchmark comparison:"
    jq -r '.benchmarks[] | "\(.name): \(.mean.point_estimate)ns"' "$CURRENT_FILE" | while read line; do
        name=$(echo "$line" | cut -d: -f1)
        current=$(echo "$line" | cut -d: -f2 | tr -d ' ')
        
        baseline=$(jq -r ".benchmarks[] | select(.name == \"$name\") | .mean.point_estimate" "$BASELINE_FILE" 2>/dev/null || echo "N/A")
        
        if [ "$baseline" != "N/A" ] && [ -n "$baseline" ]; then
            improvement=$(echo "scale=2; (($baseline - $current) / $baseline) * 100" | bc)
            echo "$name: $baseline ns -> $current ns (${improvement}% change)"
        else
            echo "$name: $current ns (no baseline)"
        fi
    done
else
    echo "jq not found. Install jq for detailed comparison."
    echo "Basic comparison:"
    echo "Baseline: $(wc -l < "$BASELINE_FILE") benchmarks"
    echo "Current:  $(wc -l < "$CURRENT_FILE") benchmarks"
fi

