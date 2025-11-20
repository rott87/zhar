#!/bin/bash
# Скрипт за инсталация на инструменти за профилиране

set -e

echo "=========================================="
echo "Инсталация на Инструменти за Профилиране"
echo "=========================================="
echo ""

# Проверка на OS
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
else
    echo "❌ Не може да се определи OS"
    exit 1
fi

echo "Операционна система: $OS"
echo ""

# 1. cargo-flamegraph
echo "1. Проверка на cargo-flamegraph..."
if command -v cargo-flamegraph &> /dev/null; then
    echo "   ✅ cargo-flamegraph е инсталиран"
    cargo-flamegraph --help 2>&1 | head -1 || true
else
    echo "   ⚠️  cargo-flamegraph не е инсталиран"
    echo "   Инсталиране..."
    cargo install flamegraph
    echo "   ✅ cargo-flamegraph инсталиран"
fi
echo ""

# 2. perf
echo "2. Проверка на perf..."
if command -v perf &> /dev/null; then
    echo "   ✅ perf е инсталиран"
    perf --version 2>&1 | head -1 || true
else
    echo "   ⚠️  perf не е инсталиран"
    echo ""
    echo "   За инсталация изпълни:"
    case $OS in
        fedora|rhel|centos)
            echo "   sudo dnf install perf"
            ;;
        ubuntu|debian)
            echo "   sudo apt install linux-perf"
            ;;
        arch|manjaro)
            echo "   sudo pacman -S perf"
            ;;
        *)
            echo "   Инсталирай perf пакета за твоя OS"
            ;;
    esac
    echo ""
    echo "   След инсталация изпълни отново този скрипт за проверка."
fi
echo ""

# 3. perf_event_paranoid
echo "3. Проверка на perf_event_paranoid..."
CURRENT_VALUE=$(cat /proc/sys/kernel/perf_event_paranoid 2>/dev/null || echo "unknown")
echo "   Текуща стойност: $CURRENT_VALUE"

if [ "$CURRENT_VALUE" != "unknown" ] && [ "$CURRENT_VALUE" -gt 0 ]; then
    echo "   ⚠️  Стойността е > 0, може да се нуждаеш от sudo права за perf"
    echo ""
    echo "   За промяна (временно):"
    echo "   sudo sysctl kernel.perf_event_paranoid=-1"
    echo ""
    echo "   За промяна (постоянно):"
    echo "   echo 'kernel.perf_event_paranoid=-1' | sudo tee -a /etc/sysctl.conf"
    echo "   sudo sysctl -p"
else
    echo "   ✅ Настройката е OK"
fi
echo ""

# 4. Проверка на готовност
echo "=========================================="
echo "Статус на Готовност"
echo "=========================================="

READY=true

if ! command -v cargo-flamegraph &> /dev/null; then
    echo "❌ cargo-flamegraph не е инсталиран"
    READY=false
else
    echo "✅ cargo-flamegraph е готов"
fi

if ! command -v perf &> /dev/null; then
    echo "❌ perf не е инсталиран"
    READY=false
else
    echo "✅ perf е готов"
fi

if [ "$READY" = true ]; then
    echo ""
    echo "✅ Всички инструменти са готови!"
    echo ""
    echo "Следващи стъпки:"
    echo "1. cd rust_core"
    echo "2. ./scripts/profile_hot_spots.sh"
else
    echo ""
    echo "⚠️  Някои инструменти липсват"
    echo "   Следвай инструкциите по-горе за инсталация"
fi

