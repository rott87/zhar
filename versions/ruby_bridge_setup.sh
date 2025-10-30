#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/6] Структура…"
mkdir -p core/bridges tools std examples
: > core/bridges/__init__.py

echo "[2/6] Ruby worker (STDIN/STDOUT JSON-RPC)…"
tee tools/ruby_worker.rb >/dev/null <<'RB'
#!/usr/bin/env ruby
# Минимален JSON-RPC мост за ЖАР (Ruby).
# Чете JSON от STDIN: {"cmd":"require","path":"json"} | {"cmd":"bundle","groups":["default"]} |
#                     {"method":"Module::method","args":[...]}
# Връща {"ok":true,"result":...} или {"ok":false,"error":"..."}.
require 'json'
$stdout.sync = true
$stdin.sync  = true

def to_jsonable(x)
  case x
  when String, Numeric, TrueClass, FalseClass, NilClass
    x
  when Array
    x.map { |e| to_jsonable(e) }
  when Hash
    x.transform_values { |v| to_jsonable(v) }
  else
    x.respond_to?(:to_h) ? to_jsonable(x.to_h) : x.to_s
  end
end

while (line = STDIN.gets)
  begin
    req = JSON.parse(line)
  rescue => e
    puts({ok:false, error:"invalid json: #{e.message}"}.to_json)
    next
  end

  begin
    if req['cmd'] == 'require'
      path = req['path']
      raise "missing path" unless path && !path.empty?
      require path
      puts({ok:true}.to_json)
      next
    elsif req['cmd'] == 'bundle'
      groups = req['groups'] || []
      begin
        require 'bundler/setup'
        if groups.is_a?(Array) && !groups.empty?
          require 'bundler'
          Bundler.require(*groups.map(&:to_sym))
        else
          require 'bundler'
          Bundler.require
        end
        puts({ok:true}.to_json)
      rescue => e
        puts({ok:false, error:"bundler: #{e.message}"}.to_json)
      end
      next
    end

    mname = req['method']
    args  = req['args'] || []
    raise "no method" unless mname && mname.is_a?(String)

    if mname.include?('::')
      parts = mname.split('::')
      meth  = parts.pop
      ctx   = parts.reduce(Object) { |acc, n| acc.const_get(n) }
      raise "method not found: #{mname}" unless ctx.respond_to?(meth)
      res = ctx.send(meth.to_sym, *args)
    else
      if Kernel.respond_to?(mname)
        res = Kernel.send(mname.to_sym, *args)
      else
        res = Object.send(mname.to_sym, *args) # може да гръмне => rescue по-долу
      end
    end

    puts({ok:true, result: to_jsonable(res)}.to_json)
  rescue => e
    puts({ok:false, error:e.message}.to_json)
  end
end
RB
chmod +x tools/ruby_worker.rb

echo "[3/6] Python мост: core/bridges/ruby_bridge.py…"
tee core/bridges/ruby_bridge.py >/dev/null <<'PY'
from __future__ import annotations
import json, os, shutil, subprocess, threading
from typing import Any, List, Optional

class RubyBridge:
    def __init__(self, ruby_bin: Optional[str] = None, worker_path: Optional[str] = None):
        self.ruby_bin = ruby_bin or os.environ.get("RUBY_BIN") or shutil.which("ruby")
        if not self.ruby_bin:
            raise RuntimeError("Ruby не е намерен (инсталирайте ruby или задайте RUBY_BIN).")
        worker_path = worker_path or os.path.join(os.getcwd(), "tools", "ruby_worker.rb")
        if not os.path.isfile(worker_path):
            raise RuntimeError(f"Липсва worker: {worker_path}")
        self.proc = subprocess.Popen(
            [self.ruby_bin, worker_path],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1
        )
        self._lock = threading.Lock()

    @staticmethod
    def available() -> bool:
        return bool(os.environ.get("RUBY_BIN") or shutil.which("ruby"))

    def _request(self, payload: dict) -> Any:
        if not self.proc or not self.proc.stdin or not self.proc.stdout:
            raise RuntimeError("Ruby процесът не е активен.")
        line = json.dumps(payload, ensure_ascii=False)
        with self._lock:
            self.proc.stdin.write(line + "\n")
            self.proc.stdin.flush()
            resp = self.proc.stdout.readline()
        if not resp:
            raise RuntimeError("Ruby worker: няма отговор.")
        data = json.loads(resp)
        if not data.get("ok", False):
            raise RuntimeError(f"Ruby грешка: {data.get('error')}")
        return data.get("result")

    def require(self, path: str) -> bool:
        try:
            self._request({"cmd": "require", "path": path})
            return True
        except Exception:
            return False

    def bundle(self, groups: Optional[List[str]] = None) -> bool:
        try:
            self._request({"cmd": "bundle", "groups": list(groups or [])})
            return True
        except Exception:
            return False

    def call(self, name: str, args: Optional[List[Any]] = None) -> Any:
        return self._request({"method": name, "args": list(args or [])})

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

_bridge: Optional[RubyBridge] = None

def get_bridge() -> RubyBridge:
    global _bridge
    if _bridge is None:
        _bridge = RubyBridge()
    return _bridge

def available() -> bool:
    try:
        return RubyBridge.available()
    except Exception:
        return False
PY

echo "[4/6] Вкарвам builtin-и в VM…"
python3 - <<'PY'
import io, re
p="core/vm.py"
s=io.open(p,encoding="utf-8").read()

# Импорт на моста в core/vm.py (ако липсва):
if "bridges.ruby_bridge" not in s:
    s = s.replace(
        "from .bridges.php_bridge import get_bridge, available as php_available",
        "from .bridges.php_bridge import get_bridge, available as php_available\nfrom .bridges.ruby_bridge import get_bridge as get_ruby_bridge, available as ruby_available"
    ) if "bridges.php_bridge" in s else s.replace(
        "import math, time, random",
        "import math, time, random\nfrom .bridges.ruby_bridge import get_bridge as get_ruby_bridge, available as ruby_available"
    )

# Добавяне на builtin-ите (след предишните stdlib котви). Ще търсим „ФорматирайДата“ и/или „PHP bridge builtins“:
insert_after = max([s.find("PHP bridge builtins"), s.find("ФорматирайДата")])
block = """

        # ---- Ruby bridge builtins ----
        self.builtins.update({
            "ИмаRuby": lambda: ruby_available(),
            "RubyИзисквай": lambda path: get_ruby_bridge().require(str(path)),
            "RubyBundle": lambda *groups: get_ruby_bridge().bundle(list(groups)),
            "RubyВикай": lambda name, args=None: get_ruby_bridge().call(str(name), list(args or [])),
            "RubyСпри": lambda: get_ruby_bridge().stop(),
        })
"""
if insert_after >= 0:
    j = insert_after
    while j < len(s) and s[j] != "\n": j += 1
    s = s[:j] + block + s[j:]
else:
    # fallback: инжектирай в края на __init__
    s = re.sub(r"(class VM:\n\s+def __init__[\s\S]*?)(\n\s+def truth\()", r"\1"+block+r"\2", s, count=1)

io.open(p,"w",encoding="utf-8").write(s)
print("  VM: Ruby builtins добавени/налични.")
PY

echo "[5/6] std/Ruby модул + демо…"
tee std/Ruby.zhar >/dev/null <<'Z'
# Модул Ruby — тънки обвивки около VM builtin-ите за Ruby.
Функция Наличен()         върни ИмаRuby() КрайФункция
Функция Изисквай(пътИлиГем) върни RubyИзисквай(пътИлиГем) КрайФункция
Функция Bundle()           върни RubyBundle() КрайФункция        # Bundler.require(:default)
Функция BundleГрупи(g1,g2) върни RubyBundle(g1, g2) КрайФункция  # пример за специфични групи
Функция Викай(име, аргументи) върни RubyВикай(име, аргументи) КрайФункция
Функция Спри()             върни RubyСпри() КрайФункция
Z

tee examples/ruby_demo.zhar >/dev/null <<'Z'
Импортирай "Ruby"

ако (Наличен()) тогава
  дай "== Ruby демо =="
  # ядро
  дай Викай("Math::sqrt", Списък(9))       # 3.0
  дай Викай("String::upcase", Списък("zhar"))  # "ZHAR"
  дай Викай("sprintf", Списък("π=%.2f", 3.14159)) # "π=3.14"

  # require на стандартна библиотека (пример: 'digest')
  Изисквай("digest")
  дай Викай("Digest::MD5::hexdigest", Списък("Жар"))
иначе
  дай "Ruby не е наличен (инсталирайте ruby или задайте RUBY_BIN)."
край
Z

echo "[6/6] Инсталация (editable), smoke, git…"
python3 -m pip install -e .
set +e
zhar run examples/ruby_demo.zhar
rc=$?
set -e
if [[ $rc -ne 0 ]]; then
  echo "❌ Smoke fail (ruby_demo rc=$rc)"; exit 2
fi
echo "✅ Smoke OK."

git add -A
git commit -m "ruby-bridge: persistent ruby worker + VM builtins; std/Ruby; ruby_demo" || echo "Няма промени за commit."
TAG="v1.0.0a1-ruby-bridge"
git tag -a "$TAG" -m "$TAG" 2>/dev/null || true
git push -u origin HEAD || true
git push origin "$TAG" || true
echo "Готово."
