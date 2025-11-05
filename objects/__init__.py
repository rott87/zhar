# Инициализация на вградените типове на ЖАР
from .dict import ZDict
from .exception import ZException
from .function import ZFunction
from .int import ZInt
from .list import ZList
from .str import ZStr

__all__ = ["ZInt", "ZStr", "ZList", "ZDict", "ZFunction", "ZException"]
