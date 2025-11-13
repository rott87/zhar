"""Тестове за Ownership Python bindings"""

import pytest
import zhar_core


def test_ownership_stats():
    """Тест за OwnershipStats"""
    stats = zhar_core.OwnershipStats(
        owned_values=10,
        borrowed_values=15,
        arc_usage=2,
        rc_usage=0,
        clones=3,
        moves=20
    )
    
    assert stats.owned_values == 10
    assert stats.borrowed_values == 15
    assert stats.arc_usage == 2
    assert stats.rc_usage == 0
    assert stats.clones == 3
    assert stats.moves == 20


def test_ownership_analyzer():
    """Тест за OwnershipAnalyzer"""
    analyzer = zhar_core.OwnershipAnalyzer()
    
    # Анализ
    stats = analyzer.analyze()
    assert isinstance(stats, zhar_core.OwnershipStats)
    
    # Препоръки
    recommendations = analyzer.get_recommendations()
    assert isinstance(recommendations, list)
    
    # Статистики
    stats2 = analyzer.get_stats()
    assert isinstance(stats2, zhar_core.OwnershipStats)


def test_check_ownership_optimality():
    """Тест за check_ownership_optimality"""
    is_optimal = zhar_core.check_ownership_optimality()
    assert isinstance(is_optimal, bool)


def test_demonstrate_ownership_analysis():
    """Тест за demonstrate_ownership_analysis"""
    result = zhar_core.demonstrate_ownership_analysis()
    assert isinstance(result, str)
    assert "successfully" in result.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

