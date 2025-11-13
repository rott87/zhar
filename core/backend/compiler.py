"""
Бекенд компилатор - компилира типизиран IR → байткод или native код

Бекендът (Rust ядро) е отговорен за:
- Компилиране на типизиран IR → байткод за ЖАР-VM (бързо стартиране, REPL, скриптове)
- Компилиране на типизиран IR → native код (AOT) за .exe/.so/.dll (максимална скорост)
"""

from typing import Optional

from ..bytecode import Code
from ..frontend.typed_ir import TypedIR
from .targets import CompilationTarget, TargetPlatform


class BackendCompiler:
    """Бекенд компилатор - компилира типизиран IR към байткод или native код."""
    
    def __init__(self):
        """Инициализира бекенд компилатор."""
        self.rust_backend_available = self._check_rust_backend()
    
    def _check_rust_backend(self) -> bool:
        """Проверява дали Rust бекендът е наличен."""
        try:
            # Опитвай се да импортираш Rust AOT функцията
            from ..rust_integration import compile_aot
            # Ако успее, Rust бекендът е наличен
            return True
        except ImportError:
            # Ако не успее, Rust бекендът не е наличен
            return False
    
    def compile(
        self,
        typed_ir: TypedIR,
        target: CompilationTarget,
    ) -> tuple[Optional[Code], Optional[bytes], Optional[str]]:
        """
        Компилира типизиран IR към целева платформа.
        
        Args:
            typed_ir: Типизиран IR
            target: Целева конфигурация
            
        Returns:
            Tuple от (bytecode, native_code, error_message)
            - bytecode: Ако target е VM_BYTECODE
            - native_code: Ако target е native
            - error_message: Ако има грешка
        """
        if target.platform == TargetPlatform.VM_BYTECODE:
            # Компилирай към байткод за VM
            bytecode = typed_ir.to_bytecode()
            return bytecode, None, None
        
        elif target.platform in (
            TargetPlatform.NATIVE_EXE,
            TargetPlatform.NATIVE_SO,
            TargetPlatform.NATIVE_DLL,
            TargetPlatform.NATIVE_DYLIB,
            TargetPlatform.NATIVE,
        ):
            # Компилирай към native код (AOT)
            if not self.rust_backend_available:
                return None, None, "Rust бекендът не е наличен за AOT компилация"
            
            native_code = self._compile_to_native(typed_ir, target)
            if native_code:
                return None, native_code, None
            else:
                return None, None, "Грешка при AOT компилация"
        
        else:
            return None, None, f"Неподдържана целева платформа: {target.platform}"
    
    def _compile_to_native(self, typed_ir: TypedIR, target: CompilationTarget) -> Optional[bytes]:
        """
        Компилира типизиран IR към native код чрез Rust ядро.
        
        Args:
            typed_ir: Типизиран IR
            target: Целева конфигурация
            
        Returns:
            Native код като bytes или None при грешка
        """
        try:
            # Сериализирай типизирания IR
            ir_dict = typed_ir.program.serialize()
            
            # Конвертирай в JSON за предаване на Rust
            import json
            ir_json = json.dumps(ir_dict).encode('utf-8')
            
            # Опитвай се да използваш Rust AOT компилатор
            try:
                from ..rust_integration import compile_aot
                
                # Определи целевата платформа
                target_map = {
                    "native_exe": "exe",
                    "native_so": "so",
                    "native_dll": "dll",
                    "native_dylib": "dylib",
                    "native": "native",
                }
                target_name = target_map.get(target.platform.value, "native")
                
                # Извикай Rust AOT компилатор
                native_code = compile_aot(
                    ir_json,
                    target=target_name,
                    optimize=target.optimize,
                    output_path=target.output_path,
                )
                
                if native_code:
                    return native_code
            except ImportError:
                # Rust AOT не е наличен - използвай fallback
                pass
            except Exception as e:
                import logging
                logger = logging.getLogger("zhar.backend")
                logger.warning(
                    f"Rust AOT компилация не успее: {e}. Използвам fallback."
                )
                logger.debug(f"Детайли за грешката: {e}", exc_info=True)
            
            # Fallback: използвай вградената имплементация
            # За сега връщаме празен binary (ще се подобри в бъдеще)
            # Това е нормално, ако Rust бекендът не е наличен
            import logging
            logger = logging.getLogger("zhar.backend")
            logger.debug(
                "Rust AOT не е наличен - използвам fallback (празен binary)"
            )
            # Връщаме празен binary, но не хвърляме грешка
            # Caller-ът трябва да провери дали native_code е празен
            return b""
            
        except Exception as e:
            import logging
            logging.getLogger("zhar.backend").error(f"Грешка при AOT компилация: {e}")
            return None


def compile_ir_to_bytecode(typed_ir: TypedIR, optimize: bool = True) -> Code:
    """
    Компилира типизиран IR към байткод за VM.
    
    Args:
        typed_ir: Типизиран IR
        optimize: Оптимизации включени
        
    Returns:
        Байткод за VM
    """
    target = CompilationTarget.vm_bytecode(optimize=optimize)
    compiler = BackendCompiler()
    bytecode, _, error = compiler.compile(typed_ir, target)
    
    if error:
        raise RuntimeError(f"Грешка при компилиране към байткод: {error}")
    
    if bytecode is None:
        raise RuntimeError("Неочаквана грешка при компилиране към байткод")
    
    return bytecode


def compile_ir_to_native(
    typed_ir: TypedIR,
    target: CompilationTarget,
) -> bytes:
    """
    Компилира типизиран IR към native код (AOT).
    
    Args:
        typed_ir: Типизиран IR
        target: Целева конфигурация
        
    Returns:
        Native код като bytes
        
    Raises:
        RuntimeError: Ако компилацията не успее
    """
    compiler = BackendCompiler()
    _, native_code, error = compiler.compile(typed_ir, target)
    
    if error:
        raise RuntimeError(f"Грешка при AOT компилация: {error}")
    
    if native_code is None:
        raise RuntimeError("Неочаквана грешка при AOT компилация")
    
    # Уверявай се, че връщаме bytes, не list
    if isinstance(native_code, list):
        native_code = bytes(native_code)
    
    if len(native_code) == 0:
        raise RuntimeError("AOT компилацията върна празен резултат (Rust модулът вероятно не е наличен или има грешка)")
    
    return native_code

