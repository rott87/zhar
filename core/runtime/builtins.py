from __future__ import annotations

def make_builtins():
    """
    Връща речник с базови вградени функции на ЖАР.
    На този етап – само Печат -> Python print.
    """
    return {
        "Печат": print,
    }

__all__ = ["make_builtins"]
