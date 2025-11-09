# Type stubs for ЖАР core modules
from typing import Any, Union, Optional, List, Dict, Callable
from typing_extensions import TypeAlias

# Common ЖАР types
ZharValue: TypeAlias = Union[int, float, str, bool, list, dict, None]
ZharFunction: TypeAlias = Callable[..., Any]
ZharBuiltins: TypeAlias = Dict[str, ZharFunction]

# VM Frame types
VMStack: TypeAlias = List[ZharValue]
VMLocals: TypeAlias = Dict[str, ZharValue]
VMGlobals: TypeAlias = Dict[str, ZharValue]

# Bytecode types  
OpCode: TypeAlias = str
Argument: TypeAlias = Union[int, str, float, bool, None]

# Parser types
TokenKind: TypeAlias = str
TokenValue: TypeAlias = str

# Exception types
ErrorType: TypeAlias = Union[str, type]