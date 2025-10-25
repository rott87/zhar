from __future__ import annotations
import json, os, subprocess, threading, queue, re, shutil, time
from pathlib import Path

class RubyBridge:
    def _preexec_limits(self):
        try:
            import resource, pwd, os
            cpu=int(os.getenv('ZHAR_BRIDGE_CPU_SECS','3'))
            mem=int(os.getenv('ZHAR_BRIDGE_MEM_MB','256'))*1024*1024
            nof=int(os.getenv('ZHAR_BRIDGE_OPEN_FILES','256'))
            resource.setrlimit(resource.RLIMIT_CPU,(cpu,cpu))
            resource.setrlimit(resource.RLIMIT_AS,(mem,mem))
            resource.setrlimit(resource.RLIMIT_NOFILE,(nof,nof))
            user=os.getenv('ZHAR_BRIDGE_USER','')
            if user:
                import pwd
                pw=pwd.getpwnam(user); os.setgid(pw.pw_gid); os.setuid(pw.pw_uid)
        except Exception:
            pass

    def __init__(self):
        self.proc = None
        self._out_q = queue.Queue()
        self._reader = None
        self._lock = threading.Lock()
        self._start()

    def _start(self):
        # server е в същата папка като този файл
        server = Path(__file__).with_name("ruby_server.rb")
        if not server.exists():
            raise RuntimeError(f"Ruby server not found: {server}")

        # root = .../zhar (…/core/bridges/ -> parents[2])
        root = Path(__file__).resolve().parents[2]
        env = os.environ.copy()

        # Позволи vendor/bundle за gems (по избор)
        vendor_bundle = root / "vendor" / "bundle"
        if vendor_bundle.exists():
            env["BUNDLE_PATH"] = str(vendor_bundle)

        cmd = ["ruby", str(server)]
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=open('logs/bridges/ruby.log','a'), text=True, bufsize=1, env=env, preexec_fn=self._preexec_limits)

        def _reader():
            for line in self.proc.stdout:
                self._out_q.put(line)

        self._reader = threading.Thread(target=_reader, daemon=True)
        self._reader.start()

    def _request(self, payload: dict):
        if not self.proc or self.proc.poll() is not None:
            raise RuntimeError("Ruby процесът не работи.")
        data = json.dumps(payload, ensure_ascii=False)
        with self._lock:
            assert self.proc.stdin is not None
            self.proc.stdin.write(data + "\n")
            self.proc.stdin.flush()
            try:
                line = self._out_q.get(timeout=float(os.getenv('ZHAR_BRIDGE_TIMEOUT_SECS','10')))
            except queue.Empty:
                raise RuntimeError("Ruby timeout")

        resp = json.loads(line)
        if resp.get("ok"):
            return resp.get("result")
        raise RuntimeError(f"Ruby грешка: {resp.get('error')}")

    def call(self, name: str, args):
        name = str(name)
        m = re.match(r'^(?:(?P<ns>[\w:]+)(?P<sep>::|\.|#))?(?P<meth>\w+)$', name)
        if not m:
            raise RuntimeError(f"Невалидно име за Ruby повикване: {name}")
        if m.group('ns') == 'String' and m.group('sep') == '::':
            raise RuntimeError("В Ruby 'upcase/strip/..' са инстансни. Използвай 'String#метод' + приемник като първи аргумент.")
        return self._request({"method": name, "args": list(args or [])})

_bridge_singleton: RubyBridge | None = None

def get_ruby_bridge() -> RubyBridge:
    """Оригиналната функция (ползва се от нашите вградени)."""
    global _bridge_singleton
    if _bridge_singleton is None:
        _bridge_singleton = RubyBridge()
    return _bridge_singleton

# --- Съвместимост с vm.py ---
def get_bridge() -> RubyBridge:
    """Име, което vm.py очаква; алиас към get_ruby_bridge()."""
    return get_ruby_bridge()

def available() -> bool:
    """Проверка дали имаме ruby и ruby_server.rb."""
    if shutil.which("ruby") is None:
        return False
    return Path(__file__).with_name("ruby_server.rb").exists()

__all__ = ["RubyBridge", "get_ruby_bridge", "get_bridge", "available"]
