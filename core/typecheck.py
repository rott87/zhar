import os
from typing import List, Tuple


def _strict_available():
    try:
        from .typecheck_strict import typecheck as _  # noqa: F401

        return True
    except Exception:
        return False


def _run_strict(program: List[Tuple]) -> list[str]:
    try:
        from .typecheck_strict import typecheck

        return list(typecheck(program))  # очакваме list[str]
    except Exception:
        # ако няма strict имплементация – не блокираме
        return []


def typecheck_quick(program: List[Tuple], *, mode: str | None = None) -> list[str]:
    """
    Soft by default:
      - ако ZHAR_TC=strict → върни реални грешки (ако има strict checker)
      - иначе → [] (не блокира изпълнението)
    """
    env = (mode or os.environ.get("ZHAR_TC", "soft")).strip().lower()
    if env in ("strict", "on", "1", "true"):
        return _run_strict(program) if _strict_available() else []
    # soft/off: не спираме потребителя в алфа
    return []
