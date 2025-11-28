from __future__ import annotations

import json
import logging
import os
import queue
import shutil
import subprocess
import threading
from pathlib import Path
from typing import IO, cast

JsonValue = object
JsonMap = dict[str, JsonValue]

logger = logging.getLogger(__name__)


class PHPBridge:
    def __init__(self, config: dict | None = None) -> None:
        self.config = config or {}
        self._proc: subprocess.Popen | None = None

    def _preexec_limits(self):
        try:
            import pwd
            import resource

            cpu = int(os.getenv("ZHAR_BRIDGE_CPU_SECS", "3"))
            mem = int(os.getenv("ZHAR_BRIDGE_MEM_MB", "256")) * 1024 * 1024
            nof = int(os.getenv("ZHAR_BRIDGE_OPEN_FILES", "256"))
            resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
            resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
            resource.setrlimit(resource.RLIMIT_NOFILE, (nof, nof))
            user = os.getenv("ZHAR_BRIDGE_USER", "")
            if user:
                pw = pwd.getpwnam(user)
                os.setgid(pw.pw_gid)
                os.setuid(pw.pw_uid)
        except Exception as exc:  # pragma: no cover - safety net
            logger.exception("Failed to apply PHP bridge limits", exc_info=exc)

    def __init__(self):
        self.proc: subprocess.Popen[str] | None = None
        self._out_q: queue.Queue[str] = queue.Queue()
        self._reader: threading.Thread | None = None
        self._lock: threading.Lock = threading.Lock()
        self._log_file: IO[str] | None = None
        self._start()

    def _start(self):
        server = Path(__file__).with_name("php_server.php")
        if not server.exists():
            raise RuntimeError(f"PHP server not found: {server}")

        root = Path(__file__).resolve().parents[2]  # .../zhar
        env = os.environ.copy()
        env["ZHAR_ROOT"] = str(root)

        # Use -n to skip system php.ini files that force-load unavailable extensions
        cmd = ["php", "-n", str(server)]
        log_path = Path("logs/bridges/php.log")
        log_path.parent.mkdir(parents=True, exist_ok=True)
        self._log_file = log_path.open("a", encoding="utf-8")
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=self._log_file,
            text=True,
            bufsize=1,
            env=env,
            preexec_fn=self._preexec_limits,  # subprocess limits set in child
        )

        def _reader():
            assert self.proc and self.proc.stdout
            for line in self.proc.stdout:
                self._out_q.put(line)

        self._reader = threading.Thread(target=_reader, daemon=True)
        self._reader.start()

    def __del__(self):
        if self._log_file and not self._log_file.closed:
            try:
                self._log_file.close()
            except Exception as exc:  # pragma: no cover - best effort
                logger.debug("Failed to close PHP bridge log file", exc_info=exc)

    def _request(self, payload: JsonMap) -> JsonMap:
        if not self.proc or self.proc.poll() is not None:
            raise RuntimeError("PHP процесът не работи.")
        data = json.dumps(payload, ensure_ascii=False)
        with self._lock:
            assert self.proc.stdin is not None
            _ = self.proc.stdin.write(data + "\n")
            self.proc.stdin.flush()
            try:
                line = self._out_q.get(
                    timeout=float(os.getenv("ZHAR_BRIDGE_TIMEOUT_SECS", "10"))
                )
            except queue.Empty as exc:
                raise RuntimeError("PHP timeout") from exc
        resp = cast("JsonMap", json.loads(line))
        if resp.get("ok"):
            return resp
        raise RuntimeError(f"PHP грешка: {resp.get('error')}")

    # -------- Public API --------
    def call(self, name: str, args: list[JsonValue] | None) -> JsonValue:
        # Поддържаме:
        #  - 'namespace\\func' (функции)
        #  - 'Class::method'   (статични методи)
        #  - 'Class#method'    (инстансни методи; първият аргумент е handle)
        name = str(name)
        response = self._request({"method": name, "args": list(args or [])})
        return response.get("result")

    def require(self, path: str) -> bool:
        response = self._request({"method": "require", "args": [str(path)]})
        return bool(response.get("result"))

    def create(self, cls: str, args: list[JsonValue] | None = None) -> JsonValue:
        # нов обект: връща handle { "__php_handle__": id, "class": "..." }
        response = self._request({"method": f"new {cls}", "args": list(args or [])})
        return response.get("result")


_bridge_singleton: PHPBridge | None = None


def get_php_bridge() -> PHPBridge:
    global _bridge_singleton
    if _bridge_singleton is None:
        _bridge_singleton = PHPBridge()
    return _bridge_singleton


# Съвместимост с vm.py
def get_bridge() -> PHPBridge:
    return get_php_bridge()


def available() -> bool:
    return (
        shutil.which("php") is not None
        and Path(__file__).with_name("php_server.php").exists()
    )


__all__ = ["PHPBridge", "get_php_bridge", "get_bridge", "available"]
