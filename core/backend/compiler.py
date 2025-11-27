"""
Бекенд компилатор - компилира типизиран IR → байткод или native код

Бекендът (Rust ядро) е отговорен за:
- Компилиране на типизиран IR → байткод за ЖАР-VM (бързо стартиране, REPL, скриптове)
- Компилиране на типизиран IR → native код (AOT) за .exe/.so/.dll (максимална скорост)

v2 API (backend-full-update):
- compile_with_result() - връща BackendResult с подробна информация
- Старият compile() метод остава за обратна съвместимост
"""

import logging
import time
import traceback
from typing import Optional

from ..bytecode import Code
from ..frontend.typed_ir import TypedIR
from .targets import CompilationTarget, TargetPlatform
from .result import BackendResult, BackendError, BackendErrorCode, ok_bytecode, ok_native, err
from .utils import serialize_ir, IR_VERSION

logger = logging.getLogger("zhar.backend")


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

    def compile_with_result(
        self,
        typed_ir: TypedIR,
        target: CompilationTarget,
    ) -> BackendResult:
        """
        Компилира типизиран IR към целева платформа (v2 API).
        
        Това е новият API, който връща BackendResult с подробна информация
        за резултата от компилацията, включително диагностика.
        
        Args:
            typed_ir: Типизиран IR
            target: Целева конфигурация
            
        Returns:
            BackendResult с bytecode, native_code, или error
        """
        start_time = time.time()
        target_name = target.platform.value if hasattr(target.platform, 'value') else str(target.platform)
        
        try:
            if target.platform == TargetPlatform.VM_BYTECODE:
                # Компилирай към байткод за VM
                return self._compile_to_bytecode_v2(typed_ir, target, start_time)

            elif target.platform in (
                TargetPlatform.NATIVE_EXE,
                TargetPlatform.NATIVE_SO,
                TargetPlatform.NATIVE_DLL,
                TargetPlatform.NATIVE_DYLIB,
                TargetPlatform.NATIVE,
            ):
                # Компилирай към native код (AOT)
                return self._compile_to_native_v2(typed_ir, target, start_time)

            else:
                return err(
                    f"Неподдържана целева платформа: {target.platform}",
                    BackendErrorCode.UNSUPPORTED_TARGET,
                    target=target_name,
                    duration_ms=(time.time() - start_time) * 1000,
                )
                
        except Exception as e:
            logger.error(f"Неочаквана грешка при компилация: {e}")
            logger.debug(traceback.format_exc())
            return err(
                f"Вътрешна грешка при компилация: {e}",
                BackendErrorCode.INTERNAL,
                target=target_name,
                duration_ms=(time.time() - start_time) * 1000,
            )

    def _compile_to_bytecode_v2(
        self,
        typed_ir: TypedIR,
        target: CompilationTarget,
        start_time: float,
    ) -> BackendResult:
        """Компилира към байткод (v2 API)."""
        try:
            bytecode = typed_ir.to_bytecode()
            duration_ms = (time.time() - start_time) * 1000
            
            result = ok_bytecode(
                bytecode,
                ir_version=IR_VERSION,
                target="vm_bytecode",
                duration_ms=duration_ms,
            )
            
            # Добави hint ако компилацията е бърза
            if duration_ms < 10:
                result.add_hint("Компилацията към байткод е бърза - подходящо за REPL")
            
            return result
            
        except Exception as e:
            logger.error(f"Грешка при генериране на байткод: {e}")
            logger.debug(traceback.format_exc())
            return err(
                f"Грешка при генериране на байткод: {e}",
                BackendErrorCode.BYTECODE_GENERATION_FAILED,
                target="vm_bytecode",
                duration_ms=(time.time() - start_time) * 1000,
            )

    def _compile_to_native_v2(
        self,
        typed_ir: TypedIR,
        target: CompilationTarget,
        start_time: float,
    ) -> BackendResult:
        """Компилира към native код (v2 API)."""
        target_name = target.platform.value if hasattr(target.platform, 'value') else str(target.platform)
        
        # Провери дали Rust backend е наличен
        if not self.rust_backend_available:
            return err(
                "Rust бекендът не е наличен за AOT компилация. "
                "Инсталирайте rust_core модула или използвайте VM bytecode.",
                BackendErrorCode.RUST_BACKEND_UNAVAILABLE,
                target=target_name,
                duration_ms=(time.time() - start_time) * 1000,
            )
        
        try:
            # Сериализирай IR с версия
            ir_json = serialize_ir(typed_ir)
            
            # Опитай v2 API първо
            native_code = self._try_compile_aot_v2(ir_json, target)
            
            if native_code is None:
                # Fallback към стария API
                native_code = self._compile_to_native(typed_ir, target)
            
            duration_ms = (time.time() - start_time) * 1000
            
            # Провери резултата
            if native_code is None:
                return err(
                    "AOT компилацията върна None - проверете логовете за детайли",
                    BackendErrorCode.AOT_COMPILATION_FAILED,
                    target=target_name,
                    duration_ms=duration_ms,
                )
            
            if len(native_code) == 0:
                return err(
                    "AOT компилацията върна празен резултат - Rust модулът "
                    "вероятно не е конфигуриран правилно",
                    BackendErrorCode.AOT_COMPILATION_FAILED,
                    target=target_name,
                    duration_ms=duration_ms,
                )
            
            result = ok_native(
                native_code,
                ir_version=IR_VERSION,
                target=target_name,
                duration_ms=duration_ms,
            )
            
            # Добави информация за размера
            size_kb = len(native_code) / 1024
            if size_kb > 1000:
                result.add_warning(f"Генерираният binary е голям: {size_kb:.1f} KB")
            
            return result
            
        except Exception as e:
            logger.error(f"Грешка при AOT компилация: {e}")
            logger.debug(traceback.format_exc())
            return err(
                f"Грешка при AOT компилация: {e}",
                BackendErrorCode.AOT_COMPILATION_FAILED,
                target=target_name,
                duration_ms=(time.time() - start_time) * 1000,
            )

    def _try_compile_aot_v2(
        self,
        ir_json: bytes,
        target: CompilationTarget,
    ) -> Optional[bytes]:
        """
        Опитва да използва v2 AOT API.
        
        Returns:
            Native код или None ако v2 API не е наличен
        """
        try:
            from ..rust_integration import compile_aot_v2
            
            target_map = {
                "native_exe": "exe",
                "native_so": "so",
                "native_dll": "dll",
                "native_dylib": "dylib",
                "native": "native",
            }
            target_name = target_map.get(target.platform.value, "native")
            
            return compile_aot_v2(
                ir_json,
                target=target_name,
                optimize=target.optimize,
                output_path=target.output_path,
            )
        except ImportError:
            # v2 API не е наличен - ще използваме fallback
            logger.debug("compile_aot_v2 не е наличен, използвам fallback")
            return None
        except Exception as e:
            logger.warning(f"compile_aot_v2 върна грешка: {e}, използвам fallback")
            return None

    def compile(
        self,
        typed_ir: TypedIR,
        target: CompilationTarget,
    ) -> tuple[Optional[Code], Optional[bytes], Optional[str]]:
        """
        Компилира типизиран IR към целева платформа (legacy API).
        
        ЗАБЕЛЕЖКА: Този метод е запазен за обратна съвместимост.
        За нови проекти използвайте compile_with_result().
        
        Args:
            typed_ir: Типизиран IR
            target: Целева конфигурация
            
        Returns:
            Tuple от (bytecode, native_code, error_message)
            - bytecode: Ако target е VM_BYTECODE
            - native_code: Ако target е native
            - error_message: Ако има грешка
        """
        # Използвай новия API и конвертирай резултата
        result = self.compile_with_result(typed_ir, target)
        return result.to_legacy_tuple()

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

