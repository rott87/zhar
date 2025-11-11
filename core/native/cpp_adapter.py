"""
Адаптер между Python CLI и C++ Core v3

Тънък слой който обвива v3 функционалността
без нарушаване на обратна съвместимост
"""

from __future__ import annotations

import os
import sys
from typing import Optional

# Try to load C++ core v3
_CPP_CORE_V3_AVAILABLE = False
_CPP_CORE_V3 = None

try:
    # Try to load through cpp_bridge
    from core.bridges import cpp_bridge
    
    if cpp_bridge.is_available():
        _CPP_CORE_V3_AVAILABLE = True
        _CPP_CORE_V3 = cpp_bridge
except ImportError:
    pass

# Fallback: try direct CFFI loading
if not _CPP_CORE_V3_AVAILABLE:
    try:
        from cffi import FFI
        
        ffi = FFI()
        ffi.cdef("""
            typedef struct ZharCompiler* ZharCompilerHandle;
            typedef struct ZharProgram* ZharProgramHandle;
            typedef struct ZharResult* ZharResultHandle;
            
            typedef struct {
                int success;
                ZharProgramHandle program;
            } ZharResult;
            
            ZharCompilerHandle zhar_compiler_create(void);
            void zhar_compiler_destroy(ZharCompilerHandle compiler);
            ZharResultHandle zhar_compile(ZharCompilerHandle compiler, const char* source);
            void zhar_result_destroy(ZharResultHandle result);
            ZharResult zhar_result_get(ZharResultHandle result);
            void zhar_program_destroy(ZharProgramHandle program);
            int zhar_program_execute(ZharProgramHandle program);
        """)
        
        # Try to load library
        lib_path = os.path.join(
            os.path.dirname(__file__),
            "cpp",
            "build-Release",
            "libzhar_cpp_core.so"
        )
        
        if os.path.exists(lib_path):
            _CPP_CORE_V3 = ffi.dlopen(lib_path)
            _CPP_CORE_V3_AVAILABLE = True
    except (ImportError, OSError):
        pass


def is_v3_available() -> bool:
    """Проверява дали v3 engine е наличен"""
    return _CPP_CORE_V3_AVAILABLE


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
        raise RuntimeError("v3 engine не е наличен. Инсталирайте libzhar_cpp_core.so")
    
    try:
        if verbose:
            print("v3: Компилиране...")
        
        # Засега използваме cpp_bridge ако е наличен
        # В бъдеще ще използваме пълния v3 compiler
        if _CPP_CORE_V3 and hasattr(_CPP_CORE_V3, 'compile'):
            # Пълна v3 имплементация (когато е готова)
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
            # Fallback: използваме стария engine
            # Това е временно, докато v3 не е напълно готов
            if verbose:
                print("v3: Fallback към стария engine (v3 все още се разработва)")
            raise RuntimeError("v3 engine все още се разработва - използвайте --engine=vm")
        
    except Exception as e:
        if verbose:
            import traceback
            traceback.print_exc()
        print(f"Грешка в v3 engine: {e}")
        return 1


def compile_v3(source: str) -> Optional[object]:
    """
    Компилира ЖАР код до ZIR чрез v3 engine
    
    Returns:
        ZirProgram object или None при грешка
    """
    if not _CPP_CORE_V3_AVAILABLE:
        return None
    
    try:
        if _CPP_CORE_V3 and hasattr(_CPP_CORE_V3, 'compile'):
            result = _CPP_CORE_V3.compile(source)
            if result.has_value():
                return result.value()
        return None
    except Exception:
        return None

