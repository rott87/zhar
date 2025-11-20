#!/usr/bin/env python3
"""
Пример за използване на режими на изпълнение в ЖАР
"""

import zhar_core

print("=" * 60)
print("🎯 РЕЖИМИ НА ИЗПЪЛНЕНИЕ - ДЕМОНСТРАЦИЯ")
print("=" * 60)
print()

# 1. Безопасен режим
print("1️⃣  Безопасен режим:")
safe_config = zhar_core.ExecutionModeConfig.safe()
print(f"   Режим: {safe_config.mode.name()}")
print(f"   Описание: {safe_config.mode.description()}")
print(f"   Строги проверки: {'✅' if safe_config.strict_type_checks else '❌'}")
print(f"   Проверка на граници: {'✅' if safe_config.bounds_checking else '❌'}")
print(f"   Проверка на null указатели: {'✅' if safe_config.null_pointer_checks else '❌'}")
print(f"   Проверка на overflow: {'✅' if safe_config.overflow_checks else '❌'}")
print(f"   Оптимизации: {'✅' if safe_config.enable_optimizations else '❌'}")
print(f"   GC: {'✅' if safe_config.enable_gc else '❌'}")
print(f"   RAII: {'✅' if safe_config.use_raii else '❌'}")
print(f"   Ownership: {'✅' if safe_config.use_ownership else '❌'}")
print()

# 2. Производителен режим
print("2️⃣  Производителен режим:")
perf_config = zhar_core.ExecutionModeConfig.performance()
print(f"   Режим: {perf_config.mode.name()}")
print(f"   Описание: {perf_config.mode.description()}")
print(f"   Строги проверки: {'✅' if perf_config.strict_type_checks else '❌'}")
print(f"   Проверка на граници: {'✅' if perf_config.bounds_checking else '❌'}")
print(f"   Оптимизации: {'✅' if perf_config.enable_optimizations else '❌'}")
print(f"   Агресивни оптимизации: {'✅' if perf_config.aggressive_optimizations else '❌'}")
print(f"   GC: {'✅' if perf_config.enable_gc else '❌'}")
print(f"   RAII: {'✅' if perf_config.use_raii else '❌'}")
print(f"   Ownership: {'✅' if perf_config.use_ownership else '❌'}")
print()

# 3. Системен режим
print("3️⃣  Системен режим:")
system_config = zhar_core.ExecutionModeConfig.system()
print(f"   Режим: {system_config.mode.name()}")
print(f"   Описание: {system_config.mode.description()}")
print(f"   Строги проверки: {'✅' if system_config.strict_type_checks else '❌'}")
print(f"   Проверка на граници: {'✅' if system_config.bounds_checking else '❌'}")
print(f"   Оптимизации: {'✅' if system_config.enable_optimizations else '❌'}")
print(f"   Агресивни оптимизации: {'✅' if system_config.aggressive_optimizations else '❌'}")
print(f"   GC: {'✅' if system_config.enable_gc else '❌'}")
print(f"   RAII: {'✅' if system_config.use_raii else '❌'}")
print(f"   Ownership: {'✅' if system_config.use_ownership else '❌'}")
print()

# 4. Execution Mode Manager
print("4️⃣  Execution Mode Manager:")
manager = zhar_core.ExecutionModeManager(zhar_core.ExecutionMode("safe"))
print(f"   Проверка на граници: {'✅' if manager.bounds_checking() else '❌'}")
print(f"   GC: {'✅' if manager.gc_enabled() else '❌'}")
print(f"   RAII: {'✅' if manager.use_raii() else '❌'}")
print()

# Промяна на режима
manager.set_mode(zhar_core.ExecutionMode("performance"))
print("   След промяна на режим:")
print(f"   Проверка на граници: {'✅' if manager.bounds_checking() else '❌'}")
print(f"   Оптимизации: {'✅' if manager.optimizations_enabled() else '❌'}")
print()

# 5. Демонстрация
print("5️⃣  Демонстрация:")
result = zhar_core.demonstrate_execution_modes()
print(f"   {result}")
print()

print("=" * 60)
print("✅✅✅ РЕЖИМИТЕ СА ДЕМОНСТРИРАНИ!")
print("=" * 60)

