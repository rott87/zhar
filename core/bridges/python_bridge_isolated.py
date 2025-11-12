"""Python Bridge с Process Isolation - Безопасна имплементация с subprocess.

Това е новата версия на Python bridge, която използва subprocess isolation
за гарантирана сигурност и resource limits.

Features:
- Process isolation (subprocess.Popen)
- Resource limits (RLIMIT_CPU, RLIMIT_AS, RLIMIT_NOFILE)
- Timeout enforcement
- Security profiles интеграция
- Error handling и recovery
"""

from __future__ import annotations

import json
import os
import pathlib
import queue
import subprocess
import sys
import threading
import time
from typing import Any

try:
    import resource
    import pwd
    HAS_RESOURCE = True
except ImportError:
    HAS_RESOURCE = False  # Windows не поддържа resource/pwd

from .base import BaseBridge, BridgeConfig
from .security import SecurityProfile, get_default_profile

_THIS_DIR = pathlib.Path(__file__).resolve().parent
_SERVER = _THIS_DIR / "python_server.py"
_LOG_PATH = pathlib.Path.cwd() / "logs" / "bridges" / "python.log"
_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)


class IsolatedPythonBridge(BaseBridge):
    """Python Bridge с process isolation и resource limits."""
    
    def __init__(self, config: BridgeConfig | None = None, profile: SecurityProfile | None = None):
        # Използваме security profile за конфигурация
        if profile:
            config = profile.to_bridge_config()
        elif config is None:
            # Използваме default profile
            default_profile = get_default_profile()
            config = default_profile.to_bridge_config()
        
        super().__init__(config)
        self.proc: subprocess.Popen[str] | None = None
        self._out_queue: queue.Queue[str] = queue.Queue()
        self._reader_thread: threading.Thread | None = None
        self._profile = profile or get_default_profile()
        
    @property
    def name(self) -> str:
        return "python_isolated"
    
    def _preexec_limits(self):
        """Задава resource limits преди стартиране на процеса."""
        if not HAS_RESOURCE:
            return  # Windows не поддържа resource limits
        
        try:
            # CPU limit (секунди)
            cpu = int(os.getenv("ZHAR_BRIDGE_CPU_SECS", str(int(self._profile.max_execution_time))))
            resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
            
            # Memory limit (bytes)
            mem = self._profile.max_memory_mb * 1024 * 1024
            resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
            
            # Open files limit
            nof = int(os.getenv("ZHAR_BRIDGE_OPEN_FILES", "256"))
            resource.setrlimit(resource.RLIMIT_NOFILE, (nof, nof))
            
            # User isolation (ако е конфигуриран)
            user = os.getenv("ZHAR_BRIDGE_USER", "")
            if user:
                pw = pwd.getpwnam(user)
                os.setgid(pw.pw_gid)
                os.setuid(pw.pw_uid)
        except Exception as e:
            # Не фейлваме, ако липсват права (напр. на Windows)
            self.logger.warning(f"Неуспешно задаване на resource limits: {e}")
    
    def _start_process(self):
        """Стартира Python server процеса."""
        if self.proc and self.proc.poll() is None:
            return  # Процесът вече работи
        
        if not _SERVER.exists():
            raise RuntimeError(f"Python server не е намерен: {_SERVER}")
        
        # Подготвяме environment
        env = os.environ.copy()
        env["ZHAR_PY_SAFE"] = "1" if self.config.safe_mode else "0"
        env["ZHAR_PY_ALLOW"] = ",".join(self.config.allowed_modules or [])
        env["ZHAR_PY_DENY"] = ",".join(self.config.denied_modules or [])
        env["ZHAR_BRIDGE_CPU_SECS"] = str(int(self._profile.max_execution_time))
        env["ZHAR_BRIDGE_MEM_MB"] = str(self._profile.max_memory_mb)
        env["ZHAR_BRIDGE_OPEN_FILES"] = "256"
        
        # Стартираме процеса
        cmd = [sys.executable, str(_SERVER)]
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=open(_LOG_PATH, "a"),
            text=True,
            bufsize=1,
            env=env,
            preexec_fn=self._preexec_limits if os.name != "nt" else None,  # Windows не поддържа preexec_fn
        )
        
        # Стартираме reader thread
        def reader():
            if not self.proc or not self.proc.stdout:
                return
            try:
                for line in self.proc.stdout:
                    self._out_queue.put(line)
            except Exception:
                pass
        
        self._reader_thread = threading.Thread(target=reader, daemon=True)
        self._reader_thread.start()
        
        self.logger.info("Python server процес стартиран (PID: %s)", self.proc.pid)
    
    def _restart_process(self):
        """Рестартира процеса."""
        try:
            if self.proc and self.proc.poll() is None:
                self.proc.terminate()
                self.proc.wait(timeout=5.0)
        except Exception:
            pass
        self.proc = None
        self._start_process()
    
    def _request(self, payload: dict) -> Any:
        """Изпраща заявка и получава отговор."""
        if not self.proc or self.proc.poll() is not None:
            self._start_process()
        
        if not self.proc or not self.proc.stdin:
            raise RuntimeError("Python server процес не е стартиран")
        
        # Изпращаме заявката
        line = json.dumps(payload, ensure_ascii=False) + "\n"
        try:
            self.proc.stdin.write(line)
            self.proc.stdin.flush()
        except Exception:
            # Процесът е умрял - рестартираме
            self._restart_process()
            if not self.proc or not self.proc.stdin:
                raise RuntimeError("Python server процес не може да се рестартира")
            self.proc.stdin.write(line)
            self.proc.stdin.flush()
        
        # Четем отговор с timeout
        try:
            response_line = self._out_queue.get(timeout=self.config.timeout)
        except queue.Empty:
            raise RuntimeError(f"Python bridge timeout ({self.config.timeout}s)")
        
        try:
            response = json.loads(response_line.strip())
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Невалиден JSON отговор: {response_line!r}")
        
        if not response.get("ok"):
            error = response.get("error", "Неизвестна грешка")
            raise RuntimeError(f"Python bridge грешка: {error}")
        
        return response.get("result")
    
    def _initialize(self) -> bool:
        """Инициализира bridge-а."""
        try:
            self._start_process()
            return True
        except Exception as e:
            self.logger.error(f"Грешка при инициализация на Python bridge: {e}")
            return False
    
    def _call_impl(self, name: str, args: list[Any]) -> Any:
        """Имплементация на извикването."""
        return self._request({
            "method": "call",
            "args": [name] + args
        })
    
    def _import_impl(self, module_name: str) -> Any:
        """Имплементация на импортирането."""
        return self._request({
            "method": "import",
            "args": [module_name]
        })
    
    def cleanup(self):
        """Почиства ресурсите."""
        super().cleanup()
        try:
            if self.proc and self.proc.poll() is None:
                self.proc.terminate()
                self.proc.wait(timeout=5.0)
        except Exception:
            pass
        self.proc = None
        self._reader_thread = None


# Backward compatibility - стария PythonBridge API
class PythonBridge(IsolatedPythonBridge):
    """Backward compatibility wrapper за стария PythonBridge API."""
    
    def __init__(self, safe: bool | None = None):
        # Конвертираме стария API към новия
        if safe is None:
            profile = get_default_profile()
        elif safe:
            from .security import STRICT_PROFILE
            profile = STRICT_PROFILE
        else:
            from .security import OPEN_PROFILE
            profile = OPEN_PROFILE
        
        super().__init__(profile=profile)
    
    @property
    def name(self) -> str:
        return "python"
    
    # import_module е наследен от BaseBridge и работи правилно
    
    def _guard_value(self, v: Any) -> Any:
        """Backward compatibility метод (не се използва в новата имплементация)."""
        return v


# Singleton helpers
_bridge_singleton: PythonBridge | None = None

def get_python_bridge() -> PythonBridge:
    """Връща singleton инстанция на Python bridge."""
    global _bridge_singleton
    if _bridge_singleton is None:
        _bridge_singleton = PythonBridge()
    return _bridge_singleton

def get_bridge() -> PythonBridge:
    """Backward compatibility функция."""
    return get_python_bridge()

def available() -> bool:
    """Проверява дали Python bridge е наличен."""
    return _SERVER.exists() and os.access(_SERVER, os.R_OK)

__all__ = ["PythonBridge", "IsolatedPythonBridge", "get_python_bridge", "get_bridge", "available"]

