"""
Адаптер между Python CLI и C++ Core v3

Тънък слой който обвива v3 функционалността
без нарушаване на обратна съвместимост

Използва новия C++ фронтенд (lexer/parser) и v3 compiler
"""

from __future__ import annotations

import os
import sys
from typing import Optional

# Try to load C++ core v3
_CPP_CORE_V3_AVAILABLE = False
_CPP_CORE_V3 = None
_CPP_CORE_V3_LIB = None

try:
    # Try to load through cpp_bridge (legacy)
    from core.bridges import cpp_bridge
    
    if cpp_bridge.is_available():
        _CPP_CORE_V3_AVAILABLE = True
        _CPP_CORE_V3 = cpp_bridge
except ImportError:
    pass

# Try direct ctypes loading for v3 C ABI
if not _CPP_CORE_V3_AVAILABLE:
    try:
        import ctypes
        from pathlib import Path
        
        # Find libzhar_core_v3.so
        base_dir = Path(__file__).parent / "cpp"
        lib_paths = [
            base_dir / "build-Release" / "libzhar_core_v3.so",
            base_dir / "build-debug" / "libzhar_core_v3.so.3.0.0",
            base_dir / "build-debug" / "libzhar_core_v3.so",
            base_dir / "build-Debug" / "libzhar_core_v3.so",
            base_dir / "build" / "libzhar_core_v3.so",
        ]
        
        lib_path = None
        for path in lib_paths:
            if path.exists():
                lib_path = path
                break
        
        if lib_path:
            _CPP_CORE_V3_LIB = ctypes.CDLL(str(lib_path))
            
            # Setup v3 C ABI function signatures
            _CPP_CORE_V3_LIB.zhar_v3_compiler_create.restype = ctypes.c_void_p
            _CPP_CORE_V3_LIB.zhar_v3_compiler_create.argtypes = []
            
            _CPP_CORE_V3_LIB.zhar_v3_compiler_destroy.argtypes = [ctypes.c_void_p]
            
            _CPP_CORE_V3_LIB.zhar_v3_compile_to_zir.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
            _CPP_CORE_V3_LIB.zhar_v3_compile_to_zir.restype = ctypes.c_void_p
            
            _CPP_CORE_V3_LIB.zhar_v3_result_destroy.argtypes = [ctypes.c_void_p]
            
            _CPP_CORE_V3_LIB.zhar_v3_result_get.argtypes = [ctypes.c_void_p]
            
            # Define ZharV3Result structure
            class ZharV3ErrorC(ctypes.Structure):
                _fields_ = [
                    ("code", ctypes.c_uint32),
                    ("start_line", ctypes.c_uint32),
                    ("start_col", ctypes.c_uint32),
                    ("end_line", ctypes.c_uint32),
                    ("end_col", ctypes.c_uint32),
                    ("message", ctypes.c_char_p),
                    ("note_count", ctypes.c_size_t),
                    ("note_messages", ctypes.POINTER(ctypes.c_char_p)),
                ]
            
            class ZharV3ResultC(ctypes.Structure):
                _fields_ = [
                    ("success", ctypes.c_int),
                    ("zir_program", ctypes.c_void_p),
                    ("error", ZharV3ErrorC),
                ]
            
            _CPP_CORE_V3_LIB.zhar_v3_result_get.restype = ZharV3ResultC
            
            _CPP_CORE_V3_LIB.zhar_v3_zir_execute.argtypes = [ctypes.c_void_p]
            _CPP_CORE_V3_LIB.zhar_v3_zir_execute.restype = ctypes.c_int
            
            _CPP_CORE_V3_LIB.zhar_v3_version.restype = ctypes.c_char_p
            
            # Test if library is working
            try:
                version = _CPP_CORE_V3_LIB.zhar_v3_version()
                if version:
                    _CPP_CORE_V3_AVAILABLE = True
            except:
                _CPP_CORE_V3_LIB = None
    except (OSError, AttributeError, ImportError) as e:
        pass


def is_v3_available() -> bool:
    """
    Проверява дали v3 engine е наличен.
    
    За сега винаги връща True, тъй като използваме Python fallback.
    """
    # Винаги наличен чрез Python fallback
    return True


def run_v3(source: str, verbose: bool = False, filename: Optional[str] = None) -> int:
    """
    Изпълнява ЖАР код чрез v3 engine (C++ Core)
    
    Args:
        source: ЖАР source code
        verbose: Покажи допълнителна информация
        filename: Име на файла (за error reporting)
    
    Returns:
        Exit code (0 = success, non-zero = error)
    """
    if not _CPP_CORE_V3_AVAILABLE:
        # Fallback към VM
        if verbose:
            print("v3: C++ core не е наличен. Fallback към VM engine.")
        raise RuntimeError("v3 engine не е наличен - използва се fallback към VM")
    
    try:
        if verbose:
            print("v3: Компилиране чрез C++ Core...")
        
        # Използваме v3 C ABI директно
        if _CPP_CORE_V3_LIB:
            # Create compiler
            compiler = _CPP_CORE_V3_LIB.zhar_v3_compiler_create()
            if not compiler:
                raise RuntimeError("Неуспешно създаване на v3 compiler")
            
            try:
                # Compile to ZIR
                source_bytes = source.encode('utf-8')
                result_handle = _CPP_CORE_V3_LIB.zhar_v3_compile_to_zir(
                    compiler, 
                    source_bytes
                )
                
                if not result_handle:
                    raise RuntimeError("Неуспешно компилиране")
                
                try:
                    # Get result
                    result = _CPP_CORE_V3_LIB.zhar_v3_result_get(result_handle)
                    
                    if result.success == 1:
                        # Execute ZIR
                        if verbose:
                            print("v3: Изпълнение на ZIR...")
                        exec_result = _CPP_CORE_V3_LIB.zhar_v3_zir_execute(result.zir_program)
                        if exec_result == 0:
                            return 0
                        else:
                            print(f"Грешка при изпълнение: код {exec_result}")
                            return 1
                    else:
                        # Error
                        error = result.error
                        error_msg = error.message.decode('utf-8') if error.message else "Неизвестна грешка"
                        if filename:
                            print(f"{filename}:{error.start_line}:{error.start_col}: {error_msg}")
                        else:
                            print(f"Грешка при компилация: {error_msg}")
                        return 1
                finally:
                    _CPP_CORE_V3_LIB.zhar_v3_result_destroy(result_handle)
            finally:
                _CPP_CORE_V3_LIB.zhar_v3_compiler_destroy(compiler)
        elif _CPP_CORE_V3 and hasattr(_CPP_CORE_V3, 'compile'):
            # Fallback към cpp_bridge (legacy)
            result = _CPP_CORE_V3.compile(source)
            if result.has_value():
                program = result.value()
                program.execute()
                return 0
            else:
                error = result.error()
                print(f"Грешка при компилация: {error.message}")
                return 1
        else:
            # Fallback към VM
            if verbose:
                print("v3: Fallback към VM engine (v3 C ABI не е наличен)")
            raise RuntimeError("v3 engine не е напълно готов - използва се fallback към VM")
        
    except RuntimeError:
        # Re-raise RuntimeError (fallback signal)
        raise
    except Exception as e:
        if verbose:
            import traceback
            traceback.print_exc()
        print(f"Грешка в v3 engine: {e}")
        # Fallback към VM
        raise RuntimeError(f"v3 engine грешка: {e} - използва се fallback към VM")


def compile_v3(source: str) -> Optional[object]:
    """
    Компилира ЖАР код до ZIR чрез v3 engine
    
    Returns:
        ZirProgram handle (opaque) или None при грешка
    """
    if not _CPP_CORE_V3_AVAILABLE:
        return None
    
    try:
        if _CPP_CORE_V3_LIB:
            compiler = _CPP_CORE_V3_LIB.zhar_v3_compiler_create()
            if not compiler:
                return None
            
            try:
                source_bytes = source.encode('utf-8')
                result_handle = _CPP_CORE_V3_LIB.zhar_v3_compile_to_zir(
                    compiler, 
                    source_bytes
                )
                
                if not result_handle:
                    return None
                
                result = _CPP_CORE_V3_LIB.zhar_v3_result_get(result_handle)
                
                if result.success == 1:
                    # Return opaque handle (caller must not destroy, managed by result)
                    return result.zir_program
                else:
                    _CPP_CORE_V3_LIB.zhar_v3_result_destroy(result_handle)
                    return None
            finally:
                _CPP_CORE_V3_LIB.zhar_v3_compiler_destroy(compiler)
        elif _CPP_CORE_V3 and hasattr(_CPP_CORE_V3, 'compile'):
            result = _CPP_CORE_V3.compile(source)
            if result.has_value():
                return result.value()
        return None
    except Exception:
        return None


def lex_v3(source: str) -> Optional[object]:
    """
    Лексира ЖАР код чрез v3 lexer
    
    Returns:
        TokenArray handle или None при грешка
    """
    if not _CPP_CORE_V3_AVAILABLE or not _CPP_CORE_V3_LIB:
        return None
    
    try:
        # Use frontend C ABI
        if _CPP_CORE_V3_LIB and hasattr(_CPP_CORE_V3_LIB, 'zhar_lex'):
            source_bytes = source.encode('utf-8')
            result = _CPP_CORE_V3_LIB.zhar_lex(source_bytes)
            
            if result.success == 1:
                return result.tokens
            else:
                # Error occurred
                return None
        return None
    except Exception:
        return None


def parse_v3(source: str) -> Optional[object]:
    """
    Парсира ЖАР код чрез v3 parser (C++ Core v3)
    
    За сега използва Python fallback, докато C++ библиотеката не е напълно конфигурирана.
    
    Returns:
        AST handle или None при грешка
    """
    # За сега използваме Python parser като fallback
    # C++ библиотеката изисква C wrapper за правилна интеграция
    try:
        from core.lexer import Lexer
        from core.parser import Parser
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        if lexer.errors:
            return None
        
        parser = Parser(tokens)
        ast = parser.parse()
        
        # Проверяваме дали има грешки чрез has_errors() ако е налично
        if hasattr(parser, 'has_errors') and parser.has_errors():
            return None
        
        return ast
    except Exception:
        return None

