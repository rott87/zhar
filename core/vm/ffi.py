"""Безопасен FFI (Foreign Function Interface) слой за VM.

Всички външни операции (файлов достъп, мрежа, системни команди) минават
през този модул за централизирана проверка и контрол.
"""

import os
import sys
from typing import Any, Callable, Dict, List, Optional, Set
from pathlib import Path

from ..exceptions import ZharVmError, ZharSecurityError


class SandboxConfig:
    """Конфигурация за sandbox режим."""
    
    def __init__(
        self,
        no_fs: bool = False,
        no_net: bool = False,
        no_subprocess: bool = False,
        no_system: bool = False,
        allowed_paths: Optional[List[str]] = None,
        max_file_size: Optional[int] = None,
    ):
        self.no_fs = no_fs  # Забрана за файлов достъп
        self.no_net = no_net  # Забрана за мрежови операции
        self.no_subprocess = no_subprocess  # Забрана за subprocess
        self.no_system = no_system  # Забрана за системни команди
        self.allowed_paths = allowed_paths or []  # Разрешени пътища за достъп
        self.max_file_size = max_file_size  # Максимален размер на файл в байтове
    
    @classmethod
    def sandbox_mode(cls) -> "SandboxConfig":
        """Създава пълен sandbox режим."""
        return cls(
            no_fs=True,
            no_net=True,
            no_subprocess=True,
            no_system=True,
        )
    
    @classmethod
    def no_fs_mode(cls) -> "SandboxConfig":
        """Създава режим без файлов достъп."""
        return cls(no_fs=True)
    
    @classmethod
    def no_net_mode(cls) -> "SandboxConfig":
        """Създава режим без мрежови операции."""
        return cls(no_net=True)
    
    def is_path_allowed(self, path: str) -> bool:
        """Проверява дали пътят е разрешен."""
        if not self.no_fs:
            return True
        
        if not self.allowed_paths:
            return False
        
        path_obj = Path(path).resolve()
        for allowed in self.allowed_paths:
            allowed_obj = Path(allowed).resolve()
            try:
                # Проверка дали пътят е под разрешения
                path_obj.relative_to(allowed_obj)
                return True
            except ValueError:
                continue
        
        return False


class FFI:
    """Безопасен FFI слой за външни операции."""
    
    def __init__(self, sandbox_config: Optional[SandboxConfig] = None):
        self.sandbox_config = sandbox_config or SandboxConfig()
        
        # Бял списък - разрешени функции
        self.whitelist: Set[str] = {
            # Безопасни операции
            "print",
            "len",
            "str",
            "int",
            "float",
            "bool",
            "list",
            "dict",
            "tuple",
            "set",
            "range",
            "enumerate",
            "zip",
            "sorted",
            "reversed",
            "min",
            "max",
            "sum",
            "abs",
            "round",
            "pow",
            "divmod",
        }
        
        # Черен списък - забранени функции
        self.blacklist: Set[str] = {
            # Опасни системни операции
            "os.system",
            "os.popen",
            "os.exec",
            "subprocess",
            "eval",
            "exec",
            "compile",
            "__import__",
            "open",  # Забранен директно, използвай ffi.call("read_file", ...)
            "file",
        }
        
        # Регистрирани функции
        self._registered_functions: Dict[str, Callable] = {}
        self._register_default_functions()
    
    def _register_default_functions(self) -> None:
        """Регистрира стандартни FFI функции."""
        # Файлови операции (ако не са забранени)
        if not self.sandbox_config.no_fs:
            self.register("read_file", self._read_file)
            self.register("write_file", self._write_file)
            self.register("file_exists", self._file_exists)
            self.register("list_dir", self._list_dir)
        
        # Мрежови операции (ако не са забранени)
        if not self.sandbox_config.no_net:
            self.register("http_get", self._http_get)
            self.register("http_post", self._http_post)
    
    def register(self, name: str, func: Callable) -> None:
        """Регистрира FFI функция."""
        if name in self.blacklist:
            raise ValueError(f"Функцията '{name}' е в черния списък и не може да бъде регистрирана")
        
        self._registered_functions[name] = func
    
    def call(self, name: str, *args: Any, **kwargs: Any) -> Any:
        """Извиква FFI функция с проверки."""
        # Проверка за черен списък
        if name in self.blacklist:
            raise ZharSecurityError(
                f"Функцията '{name}' е забранена (черен списък)"
            )
        
        # Проверка за бял списък или регистрирана функция
        if name not in self.whitelist and name not in self._registered_functions:
            raise ZharSecurityError(
                f"Функцията '{name}' не е разрешена. "
                f"Използвайте ffi.register() за да я регистрирате."
            )
        
        # Вземи функцията
        if name in self._registered_functions:
            func = self._registered_functions[name]
        else:
            # Вградена Python функция от whitelist
            func = getattr(__builtins__, name, None)
            if func is None:
                raise ZharVmError(f"Функцията '{name}' не е налична")
        
        # Извикване с error handling
        try:
            return func(*args, **kwargs)
        except PermissionError as e:
            raise ZharSecurityError(f"Нямате права за операция '{name}': {e}") from e
        except FileNotFoundError as e:
            raise ZharVmError(f"Файлът не е намерен: {e}") from e
        except OSError as e:
            raise ZharVmError(f"Операционна система грешка при '{name}': {e}") from e
        except Exception as e:
            # Конвертирай всички други грешки в ZharVmError
            raise ZharVmError(f"Грешка при изпълнение на '{name}': {e}") from e
    
    # Файлови операции
    
    def _read_file(self, path: str, encoding: str = "utf-8") -> str:
        """Чете файл с проверки."""
        if self.sandbox_config.no_fs:
            raise ZharSecurityError("Файловият достъп е забранен в sandbox режим")
        
        if not self.sandbox_config.is_path_allowed(path):
            raise ZharSecurityError(f"Достъпът до '{path}' не е разрешен")
        
        # Проверка на пътя за опасни символи
        if ".." in path or path.startswith("/"):
            # В sandbox режим не позволяваме абсолютни пътища или parent директории
            if self.sandbox_config.allowed_paths:
                raise ZharSecurityError(f"Невалиден път: {path}")
        
        path_obj = Path(path)
        
        # Проверка за размер
        if self.sandbox_config.max_file_size:
            if path_obj.exists() and path_obj.stat().st_size > self.sandbox_config.max_file_size:
                raise ZharVmError(
                    f"Файлът '{path}' е твърде голям "
                    f"(>{self.sandbox_config.max_file_size} bytes)"
                )
        
        try:
            with open(path, "r", encoding=encoding) as f:
                return f.read()
        except Exception as e:
            raise ZharVmError(f"Грешка при четене на файл '{path}': {e}") from e
    
    def _write_file(self, path: str, content: str, encoding: str = "utf-8") -> None:
        """Записва файл с проверки."""
        if self.sandbox_config.no_fs:
            raise ZharSecurityError("Файловият достъп е забранен в sandbox режим")
        
        if not self.sandbox_config.is_path_allowed(path):
            raise ZharSecurityError(f"Достъпът до '{path}' не е разрешен")
        
        # Проверка на пътя
        if ".." in path:
            if self.sandbox_config.allowed_paths:
                raise ZharSecurityError(f"Невалиден път: {path}")
        
        try:
            path_obj = Path(path)
            path_obj.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding=encoding) as f:
                f.write(content)
        except Exception as e:
            raise ZharVmError(f"Грешка при запис на файл '{path}': {e}") from e
    
    def _file_exists(self, path: str) -> bool:
        """Проверява дали файл съществува."""
        if self.sandbox_config.no_fs:
            raise ZharSecurityError("Файловият достъп е забранен в sandbox режим")
        
        if not self.sandbox_config.is_path_allowed(path):
            return False
        
        return Path(path).exists()
    
    def _list_dir(self, path: str = ".") -> List[str]:
        """Изброява файлове в директория."""
        if self.sandbox_config.no_fs:
            raise ZharSecurityError("Файловият достъп е забранен в sandbox режим")
        
        if not self.sandbox_config.is_path_allowed(path):
            raise ZharSecurityError(f"Достъпът до '{path}' не е разрешен")
        
        try:
            return [str(p) for p in Path(path).iterdir()]
        except Exception as e:
            raise ZharVmError(f"Грешка при изброяване на директория '{path}': {e}") from e
    
    # Мрежови операции
    
    def _http_get(self, url: str, timeout: float = 10.0) -> str:
        """Извършва HTTP GET заявка."""
        if self.sandbox_config.no_net:
            raise ZharSecurityError("Мрежовите операции са забранени в sandbox режим")
        
        # Проверка на URL
        if not url.startswith(("http://", "https://")):
            raise ZharSecurityError(f"Невалиден URL: {url}")
        
        try:
            import urllib.request
            with urllib.request.urlopen(url, timeout=timeout) as response:
                return response.read().decode("utf-8")
        except Exception as e:
            raise ZharVmError(f"Грешка при HTTP GET '{url}': {e}") from e
    
    def _http_post(self, url: str, data: str, timeout: float = 10.0) -> str:
        """Извършва HTTP POST заявка."""
        if self.sandbox_config.no_net:
            raise ZharSecurityError("Мрежовите операции са забранени в sandbox режим")
        
        # Проверка на URL
        if not url.startswith(("http://", "https://")):
            raise ZharSecurityError(f"Невалиден URL: {url}")
        
        try:
            import urllib.request
            import urllib.parse
            data_bytes = data.encode("utf-8")
            req = urllib.request.Request(url, data=data_bytes)
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return response.read().decode("utf-8")
        except Exception as e:
            raise ZharVmError(f"Грешка при HTTP POST '{url}': {e}") from e

