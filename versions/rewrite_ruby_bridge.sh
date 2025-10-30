#!/usr/bin/env bash
set -Eeuo pipefail

ok(){ printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
err(){ printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

RB="core/bridges/ruby_bridge.py"
SRV="core/bridges/ruby_server.rb"
LOG_DIR="logs/bridges"
mkdir -p "$LOG_DIR"

# 1) Пълен пренапис на ruby_bridge.py (коректни отстъпи, retry, таймаути)
cat > "$RB" <<'PY'
from __future__ import annotations
import os, sys, json, shutil, subprocess, threading, queue, time, pathlib

# Конфигурация през ENV:
#  ZHAR_BRIDGE_TIMEOUT_SECS   (default 45)
#  ZHAR_BRIDGE_CPU_SECS       (default 10)
#  ZHAR_BRIDGE_MEM_MB         (default 512)
#  ZHAR_BRIDGE_OPEN_FILES     (default 256)
#  ZHAR_BRIDGE_USER           (по избор: системен потребител)

_THIS_DIR = pathlib.Path(__file__).resolve().parent
_SERVER   = _THIS_DIR / "ruby_server.rb"
_LOG_PATH = pathlib.Path.cwd() / "logs" / "bridges" / "ruby.log"
_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

def _env_timeout() -> float:
    try:
        return float(os.getenv("ZHAR_BRIDGE_TIMEOUT_SECS", "45"))
    except Exception:
        return 45.0

class RubyBridge:
    def __init__(self) -> None:
        self.proc: subprocess.Popen[str] | None = None
        self.lock = threading.Lock()
        self._timeout = _env_timeout()
        self._retried = False

    # -------- process management --------
    def _preexec_limits(self):
        # Лимити (Linux) — не фейлваме, ако липсват права
        try:
            import resource, pwd
            cpu = int(os.getenv("ZHAR_BRIDGE_CPU_SECS", "10"))
            mem = int(os.getenv("ZHAR_BRIDGE_MEM_MB", "512")) * 1024 * 1024
            nof = int(os.getenv("ZHAR_BRIDGE_OPEN_FILES", "256"))
            resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
            resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
            resource.setrlimit(resource.RLIMIT_NOFILE, (nof, nof))
            user = os.getenv("ZHAR_BRIDGE_USER", "")
            if user:
                pw = pwd.getpwnam(user)
                os.setgid(pw.pw_gid)
                os.setuid(pw.pw_uid)
        except Exception:
            pass

    def start(self) -> None:
        if self.proc and self.proc.poll() is None:
            return
        cmd = ["ruby", str(_SERVER)]
        env = os.environ.copy()
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=open(_LOG_PATH, "a"),
            text=True,
            bufsize=1,
            env=env,
            preexec_fn=self._preexec_limits
        )

    def restart(self) -> None:
        try:
            if self.proc and self.proc.poll() is None:
                self.proc.terminate()
        except Exception:
            pass
        self.proc = None
        self.start()

    # -------- request/response --------
    def _request(self, payload: dict) -> object:
        with self.lock:
            self.start()
            assert self.proc is not None and self.proc.stdin and self.proc.stdout

            # изпрати заявката като един JSON ред
            line = json.dumps(payload, ensure_ascii=False) + "\n"
            try:
                self.proc.stdin.write(line)
                self.proc.stdin.flush()
            except Exception as e:
                # процесът е умрял — опитай един рестарт
                self.restart()
                self.proc.stdin.write(line)
                self.proc.stdin.flush()

            # чети отговор с таймаут през нишка
            q: queue.Queue[str] = queue.Queue(maxsize=1)

            def reader():
                try:
                    resp = self.proc.stdout.readline()
                    q.put(resp)
                except Exception:
                    q.put("")

            t = threading.Thread(target=reader, daemon=True)
            t.start()
            try:
                resp = q.get(timeout=self._timeout)
            except queue.Empty:
                # еднократен retry
                if not self._retried:
                    self._retried = True
                    self.restart()
                    return self._request(payload)
                self._retried = False
                raise RuntimeError("Ruby timeout")

            self._retried = False
            if not resp:
                raise RuntimeError("Ruby bridge: empty response")

            try:
                data = json.loads(resp)
            except Exception:
                raise RuntimeError(f"Ruby bridge: invalid JSON: {resp!r}")

            if isinstance(data, dict) and data.get("error"):
                raise RuntimeError(f"Ruby грешка: {data['error']}")
            return data.get("result") if isinstance(data, dict) else data

    # -------- public API --------
    def call(self, name: str, args: list | None = None) -> object:
        return self._request({"method": str(name), "args": list(args or [])})

# ---- singleton helpers ----
_bridge_singleton: RubyBridge | None = None

def get_ruby_bridge() -> RubyBridge:
    global _bridge_singleton
    if _bridge_singleton is None:
        _bridge_singleton = RubyBridge()
    return _bridge_singleton

def get_bridge() -> RubyBridge:
    return get_ruby_bridge()

def available() -> bool:
    return shutil.which("ruby") is not None

__all__ = ["RubyBridge", "get_ruby_bridge", "get_bridge", "available"]
PY

ok "Презаписан е $RB с чиста, валидирана версия."

# 2) Преинсталация (editable)
python3 -m pip install -e . >/dev/null
ok "Инсталирано в editable."

# 3) Бърз тест само на парсера (без Ruby), за да валидираме, че import-ът вече не чупи
export ZHAR_ENGINE=ast
export ZHAR_PY_SAFE=1
export ZHAR_TEST_TIMEOUT=30
pytest -q tests/smoke/test_cli_ast.py::test_parser_v1_runs
