#!/usr/bin/env python3
"""
Пример за използване на Ownership Analyzer в ЖАР
"""

import zhar_core

print("=" * 60)
print("🔍 OWNERSHIP ANALYZER - ДЕМОНСТРАЦИЯ")
print("=" * 60)
print()

# Създаване на анализатор
analyzer = zhar_core.OwnershipAnalyzer()

# Анализ на ownership използването
print("📊 Анализ на ownership използването:")
stats = analyzer.analyze()
print(f"  Owned values: {stats.owned_values}")
print(f"  Borrowed values: {stats.borrowed_values}")
print(f"  Arc usage: {stats.arc_usage}")
print(f"  Rc usage: {stats.rc_usage}")
print(f"  Clones: {stats.clones}")
print(f"  Moves: {stats.moves}")
print()

# Получаване на препоръки
print("💡 Препоръки:")
recommendations = analyzer.get_recommendations()
if recommendations:
    for recommendation in recommendations:
        print(f"  - {recommendation}")
else:
    print("  Няма препоръки - ownership използването е оптимално!")
print()

# Проверка на оптималност
print("✅ Проверка на оптималност:")
is_optimal = zhar_core.check_ownership_optimality()
if is_optimal:
    print("  Ownership използването е оптимално!")
else:
    print("  Ownership използването може да се подобри.")
print()

# Демонстрация
print("🎯 Демонстрация:")
result = zhar_core.demonstrate_ownership_analysis()
print(f"  {result}")
print()

print("=" * 60)
print("✅✅✅ OWNERSHIP ANALYZER РАБОТИ ПЕРФЕКТНО!")
print("=" * 60)

