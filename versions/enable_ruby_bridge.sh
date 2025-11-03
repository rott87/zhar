#!/usr/bin/env bash
set -Eeuo pipefail

# ------------------------------------------------------------
# Enable Ruby bridge for ZHAR:
# - Adds core/bridges/ruby_server.rb
# - Replaces/creates core/bridges/ruby_bridge.py
# - Patches core/vm.py to add RubyЗареди and import
# - Adds examples/ruby_demo.zhar (v1.1, fixed) and ruby_stdlib_demo.zhar (v1.2)
# Usage:
#   ./enable_ruby_bridge.sh [PATH_TO_ZHAR_ROOT]
# If path is omitted, script tries to auto-detect from CWD upwards.
# ------------------------------------------------------------

msg() { printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
warn() { printf "\033[1;33m[WARN]\033[0m %s\n" "$*"; }
err() { printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

# ---- Resolve root ----
ROOT="${1-}"

find_root() {
  local d="$PWD"
  while [[ "$d" != "/" ]]; do
    if [[ -f "$d/cli/zhar.py" ]]; then
      echo "$d"
      return 0
    fi
    d="$(dirname "$d")"
  done
  return 1
}

if [[ -z "${ROOT}" ]]; then
  if ROOT="$(find_root)"; then
    msg "Auto-detected ZHAR root: $ROOT"
  else
    err "Не намерих ZHAR корен. Подай път: ./enable_ruby_bridge.sh /път/до/zhar"
  fi
else
  [[ -f "$ROOT/cli/zhar.py" ]] || err "В $ROOT няма cli/zhar.py – това не изглежда като ZHAR root."
fi

command -v ruby >/dev/null || err "Не открих 'ruby' в PATH."
mkdir -p "$ROOT/core/bridges" "$ROOT/examples"

timestamp() { date +%Y%m%d_%H%M%S; }

# ---- 1) ruby_server.rb ----
RSRV="$ROOT/core/bridges/ruby_server.rb"
if [[ -f "$RSRV" ]]; then
  cp -f "$RSRV" "$RSRV.bak.$(timestamp)"
fi
cat > "$RSRV" <<'RUBY'
#!/usr/bin/env ruby
# frozen_string_literal: true
require 'json'
STDOUT.sync = true

AUTO_REQUIRE = {
  'Digest'    => 'digest',
  'Base64'    => 'base64',
  'Zlib'      => 'zlib',
  'CSV'       => 'csv',
  'Time'      => 'time',
  'Date'      => 'date',
  'URI'       => 'uri',
  'Net::HTTP' => 'net/http',
  'OpenSSL'   => 'openssl',
  'JSON'      => 'json',
  'YAML'      => 'yaml',
  'Set'       => 'set',
  'Pathname'  => 'pathname',
  'Socket'    => 'socket',
  'IPAddr'    => 'ipaddr',
  'Tempfile'  => 'tempfile'
}.freeze

def ensure_required(const_path)
  AUTO_REQUIRE.each do |key, lib|
    next unless const_path&.start_with?(key)
    begin
      Object.const_get(key.split('::').first)
    rescue NameError
      require lib
    else
      require lib unless $LOADED_FEATURES.any? { |f| f.end_with?("#{lib}.rb") }
    end
  end
end

def resolve_and_call(spec, args)
  if spec == 'eval'
    code = String(args[0])
    return eval(code)
  end
  if spec == 'require' || spec == 'Kernel.require'
    return require String(args[0])
  end

  m = spec.match(/\A(?:(?<ns>[\w:]+)(?<sep>::|\.|#))?(?<meth>\w+)\z/)
  raise "invalid method spec: #{spec}" unless m

  ns   = m[:ns]
  sep  = m[:sep]
  meth = m[:meth]

  ensure_required(ns) if ns

  case sep
  when '::', '.'
    target = ns ? Object.const_get(ns) : Object
    if target.respond_to?(meth)
      return target.public_send(meth, *Array(args))
    end
  when '#'
    raise 'receiver missing for instance method' unless args && args.size >= 1
    recv = args.shift
    return recv.public_send(meth, *Array(args))
  else
    return Kernel.public_send(meth, *Array(args)) if Kernel.respond_to?(meth)
  end

  raise "method not found: #{spec}"
end

while (line = STDIN.gets)
  line = line.strip
  next if line.empty?
  begin
    req    = JSON.parse(line)
    result = resolve_and_call(req['method'], req['args'])
    STDOUT.puts({ ok: true, result: result }.to_json)
  rescue Exception => e
    STDOUT.puts({ ok: false, error: "#{e.class}: #{e.message}" }.to_json)
  end
end
RUBY
chmod +x "$RSRV"
msg "ruby_server.rb е създаден/обновен."

# ---- 2) ruby_bridge.py ----
RBR="$ROOT/core/bridges/ruby_bridge.py"
if [[ -f "$RBR" ]]; then
  cp -f "$RBR" "$RBR.bak.$(timestamp)"
fi
cat > "$RBR" <<'PY'
from __future__ import annotations
import json, os, subprocess, threading, queue, re
from pathlib import Path

class RubyBridge:
    def __init__(self):
        self.proc = None
        self._out_q = queue.Queue()
        self._reader = None
        self._lock = threading.Lock()
        self._start()

    def _start(self):
        root = Path(__file__).resolve().parent.parent.parent  # .../zhar
        server = root / "core" / "bridges" / "ruby_server.rb"
        if not server.exists():
            raise RuntimeError(f"Ruby server not found: {server}")

        env = os.environ.copy()
        vendor_bundle = root / "vendor" / "bundle"
        if vendor_bundle.exists():
            env["BUNDLE_PATH"] = str(vendor_bundle)

        cmd = ["ruby", str(server)]
        self.proc = subprocess.Popen(
            cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1, env=env
        )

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
                line = self._out_q.get(timeout=10.0)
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
    global _bridge_singleton
    if _bridge_singleton is None:
        _bridge_singleton = RubyBridge()
    return _bridge_singleton
PY
msg "ruby_bridge.py е създаден/обновен."

# ---- 3) Patch core/vm.py (import + RubyЗареди) ----
VM="$ROOT/core/vm.py"
[[ -f "$VM" ]] || err "Липсва $VM – не мога да патча VM."
cp -f "$VM" "$VM.bak.$(timestamp)"

# a) Import
if ! grep -q 'from core\.bridges\.ruby_bridge import get_ruby_bridge' "$VM"; then
  if grep -n '^from __future__ import' "$VM" >/dev/null; then
    ln=$(grep -n '^from __future__ import' "$VM" | tail -1 | cut -d: -f1)
    awk -v ln="$ln" 'NR==ln{print; print "from core.bridges.ruby_bridge import get_ruby_bridge"; next} {print}' "$VM" > "$VM.tmp" && mv "$VM.tmp" "$VM"
  else
    sed -i '1i from core.bridges.ruby_bridge import get_ruby_bridge' "$VM"
  fi
  msg "Добавих import към get_ruby_bridge."
else
  msg "Import към get_ruby_bridge вече съществува."
fi

# b) RubyЗареди след RubyВикай
if grep -q 'RubyВикай' "$VM"; then
  if ! grep -q 'RubyЗареди' "$VM"; then
    # Вкарваме ред непосредствено след първото срещане на RubyВикай
    sed -i '/RubyВикай/s/$/\n        "RubyЗареди": lambda lib: get_ruby_bridge().call("require", [str(lib)]),/' "$VM"
    msg "Добавих RubyЗареди в регистъра на вградените."
  else
    msg "RubyЗареди вече присъства."
  fi
else
  warn "Не намерих RubyВикай в $VM. Прескачам добавянето на RubyЗареди."
fi

# ---- 4) examples/ruby_demo.zhar (v1.1, без вложени списъци) ----
DEMO="$ROOT/examples/ruby_demo.zhar"
cat > "$DEMO" <<'ZHAR'
# =========================================
# Ruby демо — v1.1 (нова версия, фиксирана)
# Промени:
#  - String::upcase -> String#upcase (инстансен метод)
#  - Премахнат примерът с вложен списък ([[1,2], 3])
# =========================================

Печат("== Ruby демо v1.1 ==")
Печат("Версия на скрипта: 1.1")

резултат_корен = RubyВикай("Math::sqrt", [9])
Печат("Math::sqrt(9) => ")
Печат(резултат_корен)

резултат_главни = RubyВикай("String#upcase", ["zhar"])
Печат("'zhar'.upcase => ")
Печат(резултат_главни)

резултат_strip = RubyВикай("String#strip", ["  Жар  "])
Печат("'  Жар  '.strip => ")
Печат(резултат_strip)

Печат("Готово. Ruby мостът работи коректно (v1.1).")
ZHAR
msg "examples/ruby_demo.zhar е създаден."

# ---- 5) examples/ruby_stdlib_demo.zhar (v1.2) ----
DEMO2="$ROOT/examples/ruby_stdlib_demo.zhar"
cat > "$DEMO2" <<'ZHAR'
# =========================================
# Ruby stdlib демо — v1.2
# - авто-require за Digest, Base64, JSON, YAML и др.
# - RubyЗареди("име") за явно зареждане
# =========================================

Печат("== Ruby stdlib демо v1.2 ==")

хеш = RubyВикай("Digest::SHA256.hexdigest", ["ЖАР"])
Печат("SHA256('ЖАР') => ")
Печат(хеш)

b64 = RubyВикай("Base64.strict_encode64", ["zhar"])
Печат("Base64.strict_encode64('zhar') => ")
Печат(b64)

json_рез = RubyВикай("JSON.parse", ["{\"a\":1,\"b\":[2,3]}"])
Печат("JSON.parse => ")
Печат(json_рез)

yaml_текст = "a: 1\nb:\n  - 2\n  - 3\n"
yaml_рез   = RubyВикай("YAML.safe_load", [yaml_текст])
Печат("YAML.safe_load => ")
Печат(yaml_рез)

RubyЗареди("zlib")
crc = RubyВикай("Zlib.crc32", ["zhar"])
Печат("Zlib.crc32('zhar') => ")
Печат(crc)

Печат("Готово. Ruby stdlib работи OK.")
ZHAR
msg "examples/ruby_stdlib_demo.zhar е създаден."

# ---- 6) Final info ----
printf "\n"
msg "Готово. Ruby bridge е активиран."
echo "Провери с:"
echo "  cd \"$ROOT\""
echo "  zhar run examples/ruby_demo.zhar"
echo "  zhar run examples/ruby_stdlib_demo.zhar"
printf "\n"
echo "По избор (gems):"
echo "  cd \"$ROOT\" && printf 'source \"https://rubygems.org\"\\n# gem \"httparty\"\\n' > Gemfile"
echo "  gem install bundler && bundle config set path vendor/bundle && bundle install"
echo "  # после: RubyЗареди(\"httparty\") и RubyВикай(\"HTTParty.get\", [\"https://httpbin.org/get\"])"
