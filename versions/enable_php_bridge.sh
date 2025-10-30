#!/usr/bin/env bash
set -Eeuo pipefail

# ------------------------------------------------------------
# Enable PHP bridge for ZHAR:
# - Adds core/bridges/php_server.php
# - Adds core/bridges/php_bridge.py
# - Patches core/vm.py to register PHPВикай / PHPЗареди / PHPСъздай
# - Adds examples/php_stdlib_demo.zhar and php_oop_demo.zhar
# Usage:
#   ./enable_php_bridge.sh [PATH_TO_ZHAR_ROOT]
# ------------------------------------------------------------

msg() { printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
warn() { printf "\033[1;33m[WARN]\033[0m %s\n" "$*"; }
err() { printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

ROOT="${1-}"

find_root() {
  local d="$PWD"
  while [[ "$d" != "/" ]]; do
    if [[ -f "$d/cli/zhar.py" ]]; then
      echo "$d"; return 0
    fi
    d="$(dirname "$d")"
  done
  return 1
}

if [[ -z "${ROOT}" ]]; then
  if ROOT="$(find_root)"; then
    msg "Auto-detected ZHAR root: $ROOT"
  else
    err "Не намерих ZHAR корен. Подай път: ./enable_php_bridge.sh /път/до/zhar"
  fi
else
  [[ -f "$ROOT/cli/zhar.py" ]] || err "В $ROOT няма cli/zhar.py – това не е ZHAR root."
fi

command -v php >/dev/null || err "Не открих 'php' в PATH."
mkdir -p "$ROOT/core/bridges" "$ROOT/examples"
timestamp() { date +%Y%m%d_%H%M%S; }

# ---- 1) core/bridges/php_server.php ----
PSRV="$ROOT/core/bridges/php_server.php"
[[ -f "$PSRV" ]] && cp -f "$PSRV" "$PSRV.bak.$(timestamp)"
cat > "$PSRV" <<'PHP'
#!/usr/bin/env php
<?php
declare(strict_types=1);

error_reporting(E_ALL);
ini_set('display_errors', '0');

function out(array $arr): void {
    echo json_encode($arr, JSON_UNESCAPED_UNICODE), "\n";
    @ob_flush(); @flush();
}

$OBJECTS = [];
$NEXT_ID = 1;

function make_handle(object $obj): array {
    global $OBJECTS, $NEXT_ID;
    $id = $NEXT_ID++;
    $OBJECTS[$id] = $obj;
    return ['__php_handle__' => $id, 'class' => get_class($obj)];
}

function is_handle($v): bool {
    return is_array($v) && array_key_exists('__php_handle__', $v);
}
function get_object_from_handle($h) {
    global $OBJECTS;
    if (!is_handle($h)) throw new RuntimeException("invalid handle");
    $id = $h['__php_handle__'];
    if (!isset($OBJECTS[$id])) throw new RuntimeException("unknown handle id $id");
    return $OBJECTS[$id];
}

/** Нормализира връщаните стойности до JSON-енкодируеми */
function normalize($v) {
    if (is_object($v)) {
        // ако е JsonSerializable – върни сериализирана стойност
        if ($v instanceof JsonSerializable) {
            return $v->jsonSerialize();
        }
        // иначе върни handle, за да можем да извикваме методи по-късно
        return make_handle($v);
    }
    if (is_resource($v)) {
        return (string)$v; // "resource of type stream"
    }
    return $v;
}

/** Зареди Composer autoloader, ако го намерим */
$root = getenv('ZHAR_ROOT') ?: getcwd();
$autoloads = [
    $root . '/vendor/autoload.php',
    dirname(__DIR__, 2) . '/vendor/autoload.php',
];
foreach ($autoloads as $aut) {
    if (is_file($aut)) { require_once $aut; break; }
}

while (($line = fgets(STDIN)) !== false) {
    $line = trim($line);
    if ($line === '') { continue; }
    try {
        $req = json_decode($line, true, 512, JSON_THROW_ON_ERROR);
        $spec = $req['method'] ?? null;
        $args = $req['args'] ?? [];
        if (!is_string($spec) || !is_array($args)) {
            throw new InvalidArgumentException("bad request");
        }

        // require/include на файл
        if ($spec === 'require' || $spec === 'include') {
            $file = (string)($args[0] ?? '');
            if ($file === '') throw new InvalidArgumentException("empty filename");
            $res = ($spec === 'require') ? require_once $file : include $file;
            out(['ok' => true, 'result' => (bool)$res]);
            continue;
        }

        // "new ClassName" или "ClassName#new"
        if (preg_match('/^new\s+(.+)$/', $spec, $m)) {
            $class = $m[1];
            if (!class_exists($class)) throw new RuntimeException("class not found: $class");
            $ref = new ReflectionClass($class);
            $obj = $ref->newInstanceArgs($args);
            out(['ok' => true, 'result' => make_handle($obj)]);
            continue;
        }
        if (preg_match('/^(?P<class>[\w\\\\]+)#new$/', $spec, $m)) {
            $class = $m['class'];
            if (!class_exists($class)) throw new RuntimeException("class not found: $class");
            $ref = new ReflectionClass($class);
            $obj = $ref->newInstanceArgs($args);
            out(['ok' => true, 'result' => make_handle($obj)]);
            continue;
        }

        // Разбор: Class::method | Class#method | namespace\func | func
        if (!preg_match('/^(?:(?P<ns>[\w\\\\]+)(?P<sep>::|#))?(?P<meth>\w+)$/', $spec, $m)) {
            throw new InvalidArgumentException("invalid method spec: $spec");
        }

        $ns = $m['ns'] ?? '';
        $sep = $m['sep'] ?? '';
        $meth = $m['meth'];

        if ($sep === '#') {
            if (empty($args)) throw new RuntimeException("receiver missing for instance method");
            $recv = array_shift($args);
            $obj = get_object_from_handle($recv);
            if (!method_exists($obj, $meth)) throw new RuntimeException("method not found: {$spec}");
            $res = $obj->$meth(...$args);
            out(['ok' => true, 'result' => normalize($res)]);
            continue;
        }

        if ($sep === '::' && $ns !== '') {
            if (!class_exists($ns)) throw new RuntimeException("class not found: $ns");
            if (!method_exists($ns, $meth)) throw new RuntimeException("static method not found: {$ns}::{$meth}");
            $res = $ns::$meth(...$args);
            out(['ok' => true, 'result' => normalize($res)]);
            continue;
        }

        // функция (може да е с namespace)
        $fname = $ns ? ($ns . '\\' . $meth) : $meth;
        if (!function_exists($fname)) {
            throw new RuntimeException("function not found: $fname");
        }
        $res = $fname(...$args);
        out(['ok' => true, 'result' => normalize($res)]);
    } catch (Throwable $e) {
        out(['ok' => false, 'error' => get_class($e).": ".$e->getMessage()]);
    }
}
PHP
chmod +x "$PSRV"
msg "php_server.php е създаден/обновен."

# ---- 2) core/bridges/php_bridge.py ----
PBR="$ROOT/core/bridges/php_bridge.py"
[[ -f "$PBR" ]] && cp -f "$PBR" "$PBR.bak.$(timestamp)"
cat > "$PBR" <<'PY'
from __future__ import annotations
import json, os, subprocess, threading, queue, re, shutil
from pathlib import Path
from typing import Any

class PHPBridge:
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
            cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1, env=env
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
                line = self._out_q.get(timeout=10.0)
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
    return shutil.which("php") is not None and Path(__file__).with_name("php_server.php").exists()

__all__ = ["PHPBridge", "get_php_bridge", "get_bridge", "available"]
PY
msg "php_bridge.py е създаден/обновен."

# ---- 3) Patch core/vm.py (imports + builtins) ----
VM="$ROOT/core/vm.py"
[[ -f "$VM" ]] || err "Липсва $VM – не мога да патча VM."
cp -f "$VM" "$VM.bak.$(timestamp)"

# a) import ред
if ! grep -q 'bridges\.php_bridge import get_bridge as get_php_bridge, available as php_available' "$VM"; then
  if grep -n '^from __future__ import' "$VM" >/dev/null; then
    ln=$(grep -n '^from __future__ import' "$VM" | tail -1 | cut -d: -f1)
    awk -v ln="$ln" 'NR==ln{print; print "from .bridges.php_bridge import get_bridge as get_php_bridge, available as php_available"; next} {print}' "$VM" > "$VM.tmp" && mv "$VM.tmp" "$VM"
  else
    sed -i '1i from .bridges.php_bridge import get_bridge as get_php_bridge, available as php_available' "$VM"
  fi
  msg "Добавих import към get_php_bridge."
else
  msg "Import към get_php_bridge вече присъства."
fi

# b) регистър на вградените
if grep -q 'RubyВикай' "$VM"; then
  if ! grep -q 'PHPВикай' "$VM"; then
    sed -i '/RubyВикай/s/$/\n        "PHPВикай": lambda name, args=None: get_php_bridge().call(str(name), list(args or [])),\n        "PHPЗареди": lambda файл: get_php_bridge().require(str(файл)),\n        "PHPСъздай": lambda клас, args=None: get_php_bridge().create(str(клас), list(args or [])),/' "$VM"
    msg "Добавих PHPВикай / PHPЗареди / PHPСъздай."
  else
    msg "PHP вградените вече присъстват."
  fi
else
  warn "Не намерих опорната точка до RubyВикай; провери ръчно регистратора на вградените във vm.py."
fi

# ---- 4) Примери ----
DEMO1="$ROOT/examples/php_stdlib_demo.zhar"
cat > "$DEMO1" <<'ZHAR'
# =========================================
# PHP stdlib демо — v1.0
# - Функции: function / namespace\function
# - Статични методи: Class::method
# - Без вложени списъци в аргументи
# =========================================

Печат("== PHP stdlib демо v1.0 ==")

# функции
главни = PHPВикай("strtoupper", ["zhar"])
Печат("strtoupper('zhar') => ")
Печат(главни)

хеш = PHPВикай("hash", ["sha256", "ЖАР"])
Печат("hash('sha256','ЖАР') => ")
Печат(хеш)

b64 = PHPВикай("base64_encode", ["zhar"])
Печат("base64_encode('zhar') => ")
Печат(b64)

dt  = PHPВикай("date", ["Y-m-d"])
Печат("date('Y-m-d') => ")
Печат(dt)

json = PHPВикай("json_decode", ["{\"a\":1,\"b\":2}", true])
Печат("json_decode => ")
Печат(json)

# статичен метод (пример): DateTime::createFromFormat
dt2 = PHPВикай("DateTime::createFromFormat", ["Y-m-d", "2025-10-25"])
Печат("DateTime::createFromFormat => ")
Печат(dt2)

Печат("Готово. PHP stdlib работи.")
ZHAR
msg "examples/php_stdlib_demo.zhar е създаден."

DEMO2="$ROOT/examples/php_oop_demo.zhar"
cat > "$DEMO2" <<'ZHAR'
# =========================================
# PHP OOP демо — v1.0
# - Инстансен метод през handle: Class#method
# - Първият аргумент е handle, получен от PHPСъздай("Class", [...])
# =========================================

Печат("== PHP OOP демо v1.0 ==")

# Създай DateTime обект и извикай формат()
dt = PHPСъздай("DateTime", ["2025-10-25 00:00:00"])
fmt = PHPВикай("DateTime#format", [dt, "Y-m-d"])
Печат("DateTime#format => ")
Печат(fmt)

# Пример с SplDoublyLinkedList (само демонстрация без вложени списъци)
lst = PHPСъздай("SplDoublyLinkedList", [])
# push() приема един елемент; извикваме два пъти
PHPВикай("SplDoublyLinkedList#push", [lst, "a"])
PHPВикай("SplDoublyLinkedList#push", [lst, "b"])
Печат("Списъкът е обект handle => ")
Печат(lst)

Печат("Готово. PHP OOP работи.")
ZHAR
msg "examples/php_oop_demo.zhar е създаден."

printf "\n"
msg "Готово. PHP bridge е активиран."
echo "Провери с:"
echo "  cd \"$ROOT\""
echo "  zhar run examples/php_stdlib_demo.zhar"
echo "  zhar run examples/php_oop_demo.zhar"
printf "\n"
echo "Опция (Composer):"
echo "  cd \"$ROOT\" && composer init -n && composer require guzzlehttp/guzzle"
echo "  # после: client = PHPСъздай(\"GuzzleHttp\\\\Client\", [])"
echo "  #        resp   = PHPВикай(\"GuzzleHttp\\\\Client#request\", [client, \"GET\", \"https://httpbin.org/get\"])"
echo "  #        код    = PHPВикай(\"Psr\\\\Http\\\\Message\\\\ResponseInterface#getStatusCode\", [resp])"
