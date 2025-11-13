"""
Поправка за NoneType грешки при NumPy операции.

Този модул предоставя helper функции за безопасна работа с NumPy.
"""

def safe_numpy_call(func, *args, **kwargs):
    """Безопасно извикване на NumPy функция с проверка за None."""
    try:
        import numpy as np
        if np is None:
            raise RuntimeError("NumPy не е наличен. Инсталирайте с: pip install numpy")
        
        result = func(*args, **kwargs)
        if result is None:
            raise RuntimeError(
                f"NumPy функцията '{func.__name__ if hasattr(func, '__name__') else 'unknown'}' "
                f"върна None вместо очаквана стойност"
            )
        return result
    except ImportError:
        raise RuntimeError("NumPy не е наличен. Инсталирайте с: pip install numpy")
    except AttributeError as e:
        if 'ndarray' in str(e):
            raise RuntimeError(
                f"Грешка при достъп до NumPy array: {e}. "
                f"Възможно е обектът да е None или да не е валиден NumPy array."
            )
        raise

