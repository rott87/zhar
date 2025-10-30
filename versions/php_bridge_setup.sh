#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/6] Файлова структура…"
mkdir -p core/bridges tools std examples
: > core/bridges/__init__.py

echo "[2/6] PHP worker (STDIN/STDOUT JSON-RPC)…"
tee tools/php_worker.php >/dev/null <<'PHP'
<?php
// Минимален JSON-RPC мост за ЖАР.
// Чете JSON редове от STDIN и връща {"ok":true,"result":...} или {"ok":false,"error":"..."}.
ini_set('display_errors', 'stderr');
stream_set_blocking(STDIN, true);
$autoloaded = false;

while (!feof(STDIN)) {
  $line = fgets(STDIN);
  if ($line === false) { break; }
  $req = json_decode($line, true);
  if (!is_array($req)) { echo json_encode(["ok"=>false,"error"=>"invalid json"], JSON_UNESCAPED_UNICODE)."\n"; continue; }

  if (($req['cmd'] ?? null) === 'autoload') {
    $path = $req['path'] ?? null;
    if ($path && file_exists($path)) {
      require_once $path;
      $autoloaded = true;
      echo json_encode(["ok"=>true], JSON_UNESCAPED_UNICODE)."\n";
    } else {
      echo json_encode(["ok"=>false,"error"=>"autoload not found"], JSON_UNESCAPED_UNICODE)."\n";
    }
    continue;
  }

  $method = $req['method'] ?? null;
  $args   = $req['args']   ?? [];
  try {
    if (!$method) { throw new \RuntimeException("no method"); }
    if (strpos($method, '::') !== false) {
      [$cls, $m] = explode('::', $method, 2);
      if (!method_exists($cls, $m)) { throw new \RuntimeException("method not found: $method"); }
      $res = call_user_func_array([$cls, $m], $args);
    } else {
      if (!function_exists($method)) { throw new \RuntimeException("function not found: $method"); }
      $res = call_user_func_array($method, $args);
    }
    echo json_encode(["ok"=>true,"result"=>$res], JSON_UNESCAPED_UNICODE)."\n";
  } catch (\Throwable $e) {
    echo json_encode(["ok"=>false,"error"=>$e->getMessage()], JSON_UNESCAPED_UNICODE)."\n";
  }
}
PHP

echo "[3/6] Python мост в ЖАР (core/bridges/php_bridge.py)…"
tee core/bridges/php_bridge.py >/dev/null <<'PY'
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
PY

echo "[4/6] VM builtin-и за PHP моста…"
python3 - <<'PY'
import io, re, sys
p="core/vm.py"
s=io.open(p,encoding="utf-8").read()

# 1) import на моста
if "core.bridges.php_bridge" not in s:
    s = s.replace("import math, time, random", "import math, time, random\nfrom .bridges.php_bridge import get_bridge, available as php_available") 

# 2) регистрирайте builtin-и (еднократно) — след self.builtins.update({...}) основния блок
anchor = "self.builtins.setdefault(\"ФорматирайДата\""
i = s.find(anchor)
block = """

        # ---- PHP bridge builtins ----
        self.builtins.update({
            "ИмаPHP": lambda : php_available(),
            "PHPАвтолоуд": lambda path: get_bridge().autoload(str(path)),
            "PHPВикай": lambda name, args=None: get_bridge().call(str(name), list(args or [])),
            "PHPСпри": lambda : get_bridge().stop(),
        })
"""
if i!=-1:
    j=i
    while j<len(s) and s[j]!="\n": j+=1
    s = s[:j] + block + s[j:]
else:
    # ако котвата липсва, добавяме в края на __init__
    s = re.sub(r"(class VM:\n\s+def __init__[\s\S]*?)(\n\s+def truth\()", r"\1"+block+r"\2", s, count=1)

io.open(p,"w",encoding="utf-8").write(s)
print("  VM updated: PHP builtins добавени.")
PY

echo "[5/6] std/PHP модул + пример…"
tee std/PHP.zhar >/dev/null <<'Z'
# Модул PHP — тънки обвивки към builtin-ите на моста.
Функция Наличен()      върни ИмаPHP() КрайФункция
Функция ЗаредиАвтолоуд(път) върни PHPАвтолоуд(път) КрайФункция
Функция Викай(име, аргументи) върни PHPВикай(име, аргументи) КрайФункция
Функция Спри()         върни PHPСпри() КрайФункция
Z

tee examples/php_demo.zhar >/dev/null <<'Z'
Импортирай "PHP"
ако (Наличен()) тогава
  дай "== PHP демо =="
  дай Викай("strlen", Списък("Жар"))
  дай Викай("strtoupper", Списък("zhar"))
  # ако имаш Composer проект:
  # ЗаредиАвтолоуд("vendor/autoload.php")
  # дай Викай("Some\\Namespaced\\Class::staticMethod", Списък(1,2,3))
иначе
  дай "PHP не е наличен (инсталирайте php-cli или задайте PHP_BIN)."
край
Z

echo "[6/6] Инсталация + smoke + git…"
python3 -m pip install -e .
set +e
zhar run examples/php_demo.zhar
rc=$?
set -e
if [[ $rc -ne 0 ]]; then
  echo "❌ Smoke fail (php_demo rc=$rc)"; exit 2
fi
echo "✅ Smoke OK."

git add -A
git commit -m "php-bridge: persistent php worker + VM builtins; std/PHP; php_demo" || echo "Няма промени за commit."
TAG="v1.0.0a1-php-bridge"
git tag -a "$TAG" -m "$TAG" 2>/dev/null || true
git push -u origin HEAD || true
git push origin "$TAG" || true
echo "Готово."
