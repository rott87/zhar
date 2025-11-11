"""
UTF-8 инициализация за Python CLI приложения.

Осигурява правилна конфигурация на stdin/stdout/stderr за UTF-8,
дори когато локалата на системата не е настроена правилно.
"""

import sys
from typing import Optional


def configure_utf8_io(
    stdout: bool = True,
    stderr: bool = True,
    stdin: bool = True,
    strict: bool = False
) -> dict[str, bool]:
    """
    Реконфигурира stdin/stdout/stderr за UTF-8 encoding.
    
    Това гарантира правилно извеждане на Unicode текст, дори когато
    локалата на системата не е настроена правилно (например на Windows
    или в CI среди).
    
    Args:
        stdout: Реконфигурирай stdout (по подразбиране: True)
        stderr: Реконфигурирай stderr (по подразбиране: True)
        stdin: Реконфигурирай stdin (по подразбиране: True)
        strict: Хвърли изключение при грешка (по подразбиране: False)
        
    Returns:
        Речник с резултати за всеки поток:
        {
            'stdout': True/False,
            'stderr': True/False,
            'stdin': True/False
        }
        
    Example:
        >>> results = configure_utf8_io()
        >>> print(results)
        {'stdout': True, 'stderr': True, 'stdin': True}
    """
    results = {
        'stdout': False,
        'stderr': False,
        'stdin': False
    }
    
    # Реконфигуриране на stdout
    if stdout and hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            results['stdout'] = True
        except (AttributeError, ValueError, OSError) as e:
            if strict:
                raise RuntimeError(f"Failed to reconfigure stdout: {e}") from e
    
    # Реконфигуриране на stderr
    if stderr and hasattr(sys.stderr, "reconfigure"):
        try:
            sys.stderr.reconfigure(encoding="utf-8")
            results['stderr'] = True
        except (AttributeError, ValueError, OSError) as e:
            if strict:
                raise RuntimeError(f"Failed to reconfigure stderr: {e}") from e
    
    # Реконфигуриране на stdin
    if stdin and hasattr(sys.stdin, "reconfigure"):
        try:
            sys.stdin.reconfigure(encoding="utf-8")
            results['stdin'] = True
        except (AttributeError, ValueError, OSError) as e:
            if strict:
                raise RuntimeError(f"Failed to reconfigure stdin: {e}") from e
    
    return results


def ensure_utf8_io():
    """
    Удобна функция за бързо конфигуриране на всички I/O потоци за UTF-8.
    
    Това е функцията, която трябва да се извика в началото на CLI приложения.
    Тя автоматично конфигурира stdout, stderr и stdin за UTF-8.
    
    Example:
        >>> ensure_utf8_io()
        >>> print("Български текст")  # Винаги работи правилно
    """
    configure_utf8_io(stdout=True, stderr=True, stdin=True, strict=False)


# Автоматично конфигуриране при импортиране (ако е желано)
# За CLI приложения, импортирайте този модул в началото на main модула
# и извикайте ensure_utf8_io() преди всякаква I/O операция

