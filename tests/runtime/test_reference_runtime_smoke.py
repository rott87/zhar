"""Smoke тестове за reference_runtime - проверка за забиване и RAM проблеми."""

from core.reference_runtime import compile_and_run, get_core_capabilities


def test_reference_runtime_smoke():
    """Базов smoke тест - проверява дали runtime работи без забиване."""
    # Тест 1: get_core_capabilities
    caps = get_core_capabilities()
    assert caps is not None
    assert "engine_name" in caps
    assert caps["engine_name"] == "reference-runtime"
    
    # Тест 2: compile_and_run - проста програма
    result = compile_and_run('нека x = 5\nвръщай x')
    assert result["success"] is True
    # run_module връща globals dict, не само резултата
    assert isinstance(result["result"], dict)
    assert result["result"].get("x") == 5
    
    # Тест 3: compile_and_run - с аритметика
    result = compile_and_run('нека x = 10\nнека y = 20\nнека z = x + y\nвръщай z')
    assert result["success"] is True
    # run_module връща globals dict
    assert isinstance(result["result"], dict)
    assert result["result"].get("z") == 30


def test_reference_runtime_no_hang():
    """Проверява дали runtime не забива при прости програми."""
    # Проста програма трябва да завърши бързо
    result = compile_and_run('нека x = 42\nвръщай x')
    assert result["success"] is True
    # run_module връща globals dict
    assert isinstance(result["result"], dict)
    assert result["result"].get("x") == 42

