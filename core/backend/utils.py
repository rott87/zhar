"""
Backend Utilities - помощни функции за backend компилатор

Този модул съдържа utility функции за сериализация на IR,
валидация и други помощни операции.

Част от backend-full-update (non-breaking).
"""

import json
import hashlib
import time
from typing import Any, Optional
from dataclasses import dataclass


# Текуща версия на IR формата
IR_VERSION = "1"


@dataclass
class SerializedIR:
    """Сериализиран IR с метаданни."""
    
    data: bytes
    version: str
    checksum: str
    timestamp: float
    
    def to_dict(self) -> dict:
        """Конвертира в dict."""
        return {
            "data": self.data.decode("utf-8") if isinstance(self.data, bytes) else self.data,
            "version": self.version,
            "checksum": self.checksum,
            "timestamp": self.timestamp,
        }


def serialize_ir(typed_ir: Any, version: str = IR_VERSION) -> bytes:
    """
    Сериализира TypedIR към JSON bytes с версия.
    
    Добавя метаданни за версия и timestamp, което позволява
    валидация при десериализация.
    
    Args:
        typed_ir: TypedIR обект (трябва да има program.serialize())
        version: Версия на IR формата
        
    Returns:
        JSON bytes с IR данни и метаданни
        
    Raises:
        ValueError: Ако typed_ir не може да се сериализира
    """
    try:
        # Извличай данните от typed_ir
        if hasattr(typed_ir, "program") and hasattr(typed_ir.program, "serialize"):
            ir_dict = typed_ir.program.serialize()
        elif hasattr(typed_ir, "serialize"):
            ir_dict = typed_ir.serialize()
        elif isinstance(typed_ir, dict):
            ir_dict = typed_ir
        else:
            raise ValueError(f"Не може да се сериализира typed_ir от тип {type(typed_ir)}")
        
        # Обогати с метаданни
        wrapped = {
            "ir_version": version,
            "timestamp": time.time(),
            "ir": ir_dict,
        }
        
        # Конвертирай в JSON bytes
        json_str = json.dumps(wrapped, ensure_ascii=False, indent=None)
        return json_str.encode("utf-8")
        
    except Exception as e:
        raise ValueError(f"Грешка при сериализация на IR: {e}") from e


def deserialize_ir(data: bytes) -> tuple[dict, str]:
    """
    Десериализира IR от JSON bytes.
    
    Args:
        data: JSON bytes с IR данни
        
    Returns:
        Tuple от (ir_dict, version)
        
    Raises:
        ValueError: Ако данните са невалидни
    """
    try:
        wrapped = json.loads(data.decode("utf-8"))
        
        if "ir_version" not in wrapped:
            # Стар формат без версия - приемаме версия "0"
            return wrapped, "0"
        
        version = wrapped["ir_version"]
        ir_dict = wrapped.get("ir", wrapped)
        
        return ir_dict, version
        
    except json.JSONDecodeError as e:
        raise ValueError(f"Невалиден JSON формат: {e}") from e
    except Exception as e:
        raise ValueError(f"Грешка при десериализация на IR: {e}") from e


def validate_ir_version(data: bytes, expected_version: str = IR_VERSION) -> bool:
    """
    Валидира версията на IR данни.
    
    Args:
        data: JSON bytes с IR данни
        expected_version: Очаквана версия
        
    Returns:
        True ако версията съвпада, False иначе
    """
    try:
        _, version = deserialize_ir(data)
        return version == expected_version
    except ValueError:
        return False


def compute_ir_checksum(data: bytes) -> str:
    """
    Изчислява checksum на IR данни.
    
    Args:
        data: Bytes за хеширане
        
    Returns:
        SHA256 hex digest
    """
    return hashlib.sha256(data).hexdigest()


def create_serialized_ir(typed_ir: Any, version: str = IR_VERSION) -> SerializedIR:
    """
    Създава пълен SerializedIR обект с метаданни.
    
    Args:
        typed_ir: TypedIR обект
        version: Версия на IR формата
        
    Returns:
        SerializedIR с data, version, checksum, timestamp
    """
    data = serialize_ir(typed_ir, version)
    return SerializedIR(
        data=data,
        version=version,
        checksum=compute_ir_checksum(data),
        timestamp=time.time(),
    )


def get_target_extension(target: str) -> str:
    """
    Връща файлово разширение за дадена целева платформа.
    
    Args:
        target: Име на целева платформа
        
    Returns:
        Файлово разширение (без точка)
    """
    extensions = {
        "native_exe": "exe",
        "native_so": "so",
        "native_dll": "dll",
        "native_dylib": "dylib",
        "native": "",  # Без разширение за generic native
        "vm_bytecode": "zbc",
    }
    return extensions.get(target.lower(), "")


def get_output_filename(source_path: str, target: str) -> str:
    """
    Генерира изходно име на файл базирано на източника и целта.
    
    Args:
        source_path: Път до изходния .zhar файл
        target: Целева платформа
        
    Returns:
        Път до изходния файл
    """
    import os
    
    # Извлечи базовото име без разширение
    base = os.path.splitext(os.path.basename(source_path))[0]
    
    # Добави целевото разширение
    ext = get_target_extension(target)
    if ext:
        return f"{base}.{ext}"
    else:
        return base


def is_rust_backend_available() -> bool:
    """
    Проверява дали Rust backend-ът е наличен.
    
    Returns:
        True ако Rust backend е наличен, False иначе
    """
    try:
        from ..rust_integration import compile_aot
        return True
    except ImportError:
        return False


def get_backend_info() -> dict:
    """
    Връща информация за налични backend-и.
    
    Returns:
        Dict с информация за backend-и
    """
    info = {
        "python_vm": True,  # Винаги наличен
        "rust_aot": is_rust_backend_available(),
        "ir_version": IR_VERSION,
    }
    
    # Провери за C++ backend
    try:
        import ctypes
        # Опитай да заредиш C++ библиотека (placeholder)
        info["cpp_backend"] = False  # TODO: Имплементирай
    except Exception:
        info["cpp_backend"] = False
    
    return info

