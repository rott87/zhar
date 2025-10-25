import os, subprocess, sys, shutil, textwrap, tempfile, json

def run(cmd, env=None, timeout=10):
    e = os.environ.copy()
    if env: e.update(env)
    return subprocess.run(cmd, env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)

def test_parser_v1_runs():
    code = textwrap.dedent('''
    Печат("ok"); a=[1,2,[3,4],{"k":"v"}]; Печат(a); Печат(1+2*3)
    ''')
    r = run(["zhar","-E","ast","run","-e",code], env={"ZHAR_ENGINE":"ast"})
    assert r.returncode == 0, r.stderr
    assert "ok" in r.stdout
    assert "[1, 2, [3, 4], {'k': 'v'}]" in r.stdout

def test_python_bridge_safe_allows_math():
    code = 'Печат( PythonВикай("math.sqrt", [16]) )'
    r = run(["zhar","-E","ast","run","-e",code], env={"ZHAR_ENGINE":"ast","ZHAR_PY_SAFE":"1"})
    assert "4.0" in r.stdout

def test_python_bridge_safe_blocks_os():
    code = 'Печат( PythonВикай("os.system", ["echo HACK"]) )'
    r = run(["zhar","-E","ast","run","-e",code], env={"ZHAR_ENGINE":"ast","ZHAR_PY_SAFE":"1"})
    assert r.returncode != 0 or "забранен модул" in (r.stdout+r.stderr)

def test_ruby_bridge_optional():
    if shutil.which("ruby") is None:
        return
    code = 'Печат( RubyВикай("String#upcase", ["zhar"]) )'
    r = run(["zhar","-E","ast","run","-e",code], env={"ZHAR_ENGINE":"ast"})
    assert "ZHAR" in r.stdout

def test_php_bridge_optional():
    if shutil.which("php") is None:
        return
    code = 'Печат( PHPВикай("strtoupper", ["alpha"]) )'
    r = run(["zhar","-E","ast","run","-e",code], env={"ZHAR_ENGINE":"ast"})
    assert "ALPHA" in r.stdout
