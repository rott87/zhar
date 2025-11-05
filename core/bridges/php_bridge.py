from __future__ import annotations

import json
import os
import queue
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import Any


class PHPBridge:
    def _preexec_limits(self):
        try:
            import os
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
                import pwd

                pw = pwd.getpwnam(user)
                os.setgid(pw.pw_gid)
                os.setuid(pw.pw_uid)
        except Exception:
            pass

    def __init__(self):
        self.proc: subprocess.Popen[str] | None = None
        self._out_q: queue.Queue[str] = queue.Queue()
        self._reader = None
        self._lock = threading.Lock()
        self._start()

    def _start(self):
        server = Path(__file__).with_name("php_server.php")
        if not server.exists():
            raise RuntimeError(f"PHP server not found: {server}")

        root = Path(__file__).resolve().parents[2]  # .../zhar
        env = os.environ.copy()
        env["ZHAR_ROOT"] = str(root)

        cmd = ["php", str(server)]
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=open("logs/bridges/php.log", "a"),
            text=True,
            bufsize=1,
            env=env,
            preexec_fn=self._preexec_limits,
        )

        def _reader():
            assert self.proc and self.proc.stdout
            for line in self.proc.stdout:
                self._out_q.put(line)

        self._reader = threading.Thread(target=_reader, daemon=True)
        self._reader.start()

    def _request(self, payload: dict) -> Any:
        if not self.proc or self.proc.poll() is not None:
            raise RuntimeError("PHP процесът не работи.")
        data = json.dumps(payload, ensure_ascii=False)
        with self._lock:
            assert self.proc.stdin is not None
            self.proc.stdin.write(data + "\n")
            self.proc.stdin.flush()
            try:
                line = self._out_q.get(
                    timeout=float(os.getenv("ZHAR_BRIDGE_TIMEOUT_SECS", "10"))
                )
            except queue.Empty:
                raise RuntimeError("PHP timeout")
        resp = json.loads(line)
        if resp.get("ok"):
            return resp.get("result")
        raise RuntimeError(f"PHP грешка: {resp.get('error')}")

    # -------- Public API --------
    def call(self, name: str, args: list[Any] | None) -> Any:
        # Поддържаме:
        #  - 'namespace\\func' (функции)
        #  - 'Class::method'   (статични методи)
        #  - 'Class#method'    (инстансни методи; първият аргумент е handle)
        name = str(name)
        return self._request({"method": name, "args": list(args or [])})

    def require(self, path: str) -> bool:
        return bool(self._request({"method": "require", "args": [str(path)]}))

    def create(self, cls: str, args: list[Any] | None = None) -> Any:
        # нов обект: връща handle { "__php_handle__": id, "class": "..." }
        return self._request({"method": f"new {cls}", "args": list(args or [])})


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
