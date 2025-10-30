from __future__ import annotations
import json, os, shutil, subprocess, threading
from typing import Any, List, Optional

class PhpBridge:
    def __init__(self, php_bin: Optional[str] = None, worker_path: Optional[str] = None):
        self.php_bin = php_bin or os.environ.get("PHP_BIN") or shutil.which("php")
        if not self.php_bin:
            raise RuntimeError("PHP не е намерен (инсталирайте php-cli или задайте PHP_BIN).")
        worker_path = worker_path or os.path.join(os.getcwd(), "tools", "php_worker.php")
        if not os.path.isfile(worker_path):
            raise RuntimeError(f"Липсва worker: {worker_path}")
        # persistent process
        self.proc = subprocess.Popen(
            [self.php_bin, worker_path],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1  # line-buffered
        )
        self._lock = threading.Lock()

    def available() -> bool:  # type: ignore[override]
        return bool(os.environ.get("PHP_BIN") or shutil.which("php"))

    def request(self, payload: dict) -> Any:
        if not self.proc or not self.proc.stdin or not self.proc.stdout:
            raise RuntimeError("PHP процесът не е активен.")
        line = json.dumps(payload, ensure_ascii=False)
        with self._lock:
            self.proc.stdin.write(line + "\n")
            self.proc.stdin.flush()
            resp = self.proc.stdout.readline()
        if not resp:
            raise RuntimeError("PHP worker: няма отговор.")
        data = json.loads(resp)
        if not data.get("ok", False):
            raise RuntimeError(f"PHP грешка: {data.get('error')}")
        return data.get("result")

    def autoload(self, path: str) -> bool:
        try:
            self.request({"cmd": "autoload", "path": path})
            return True
        except Exception:
            return False

    def call(self, name: str, args: Optional[List[Any]] = None) -> Any:
        return self.request({"method": name, "args": list(args or [])})

    def stop(self) -> None:
        try:
            if self.proc and self.proc.stdin:
                self.proc.stdin.close()
        finally:
            try:
                if self.proc:
                    self.proc.terminate()
            except Exception:
                pass

_bridge: Optional[PhpBridge] = None

def get_bridge() -> PhpBridge:
    global _bridge
    if _bridge is None:
        _bridge = PhpBridge()
    return _bridge

def available() -> bool:
    try:
        return PhpBridge.available()
    except Exception:
        return False
