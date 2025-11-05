from __future__ import annotations


def make_builtins():
    """Вградени функции на ЖАР – MVP."""
    return {
        "Печат": print,
    }


__all__ = ["make_builtins"]
