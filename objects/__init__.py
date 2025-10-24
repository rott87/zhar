# Инициализация на вградените типове на ЖАР
from .int import ZInt
from .str import ZStr
from .list import ZList
from .dict import ZDict
from .function import ZFunction
from .exception import ZException

__all__ = ["ZInt", "ZStr", "ZList", "ZDict", "ZFunction", "ZException"]
