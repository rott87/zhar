#!/usr/bin/env python3
"""
Пример за използване на режими на изпълнение с VM в ЖАР
"""

import zhar_core

print("=" * 60)
print("🎯 РЕЖИМИ НА ИЗПЪЛНЕНИЕ - VM ПРИМЕР")
print("=" * 60)
print()

# 1. Безопасен режим
print("1️⃣  Безопасен режим:")
try:
    vm = zhar_core.ZharVM.safe()
    print(f"   Режим: {vm.execution_mode()}")
    print(f"   Проверка на граници: {'✅' if vm.execution_mode_manager().bounds_checking() else '❌'}")
    print(f"   GC: {'✅' if vm.execution_mode_manager().gc_enabled() else '❌'}")
    print(f"   Оптимизации: {'✅' if vm.execution_mode_manager().optimizations_enabled() else '❌'}")
except Exception as e:
    print(f"   Грешка: {e}")
print()

# 2. Производителен режим
print("2️⃣  Производителен режим:")
try:
    vm = zhar_core.ZharVM.performance()
    print(f"   Режим: {vm.execution_mode()}")
    print(f"   Проверка на граници: {'✅' if vm.execution_mode_manager().bounds_checking() else '❌'}")
    print(f"   GC: {'✅' if vm.execution_mode_manager().gc_enabled() else '❌'}")
    print(f"   Оптимизации: {'✅' if vm.execution_mode_manager().optimizations_enabled() else '❌'}")
    print(f"   Агресивни оптимизации: {'✅' if vm.execution_mode_manager().aggressive_optimizations() else '❌'}")
except Exception as e:
    print(f"   Грешка: {e}")
print()

# 3. Системен режим
print("3️⃣  Системен режим:")
try:
    vm = zhar_core.ZharVM.system()
    print(f"   Режим: {vm.execution_mode()}")
    print(f"   Проверка на граници: {'✅' if vm.execution_mode_manager().bounds_checking() else '❌'}")
    print(f"   GC: {'✅' if vm.execution_mode_manager().gc_enabled() else '❌'}")
    print(f"   RAII: {'✅' if vm.execution_mode_manager().use_raii() else '❌'}")
    print(f"   Ownership: {'✅' if vm.execution_mode_manager().use_ownership() else '❌'}")
except Exception as e:
    print(f"   Грешка: {e}")
print()

# 4. Промяна на режима
print("4️⃣  Промяна на режима:")
try:
    vm = zhar_core.ZharVM.safe()
    print(f"   Начален режим: {vm.execution_mode()}")
    print(f"   Проверка на граници: {'✅' if vm.execution_mode_manager().bounds_checking() else '❌'}")
    
    vm.set_execution_mode(zhar_core.ExecutionMode("performance"))
    print(f"   След промяна: {vm.execution_mode()}")
    print(f"   Проверка на граници: {'✅' if vm.execution_mode_manager().bounds_checking() else '❌'}")
except Exception as e:
    print(f"   Грешка: {e}")
print()

print("=" * 60)
print("✅✅✅ РЕЖИМИТЕ СА ДЕМОНСТРИРАНИ!")
print("=" * 60)

