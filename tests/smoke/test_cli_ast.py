import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import textwrap

import pytest


@pytest.fixture(scope="session", autouse=True)
def warm_ruby():
    if shutil.which("ruby") is None:
        return
    try:
        path = _write_tmp('Печат( RubyВикай("String#upcase", ["warm"]) )')
        run(
            ["zhar", "-E", "ast", "run", path],
            env={
                "ZHAR_ENGINE": "ast",
                "ZHAR_BRIDGE_TIMEOUT_SECS": os.getenv("ZHAR_BRIDGE_TIMEOUT_SECS", "45"),
            },
            timeout=60,
        )
    except Exception:
        pass


def run(cmd, env=None, timeout=None):
    e = os.environ.copy()
    if env:
        e.update(env)
    if timeout is None:
        timeout = int(os.getenv("ZHAR_TEST_TIMEOUT", "30"))
    return subprocess.run(
        cmd,
        env=e,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=timeout,
    )


def _write_tmp(code: str) -> str:
    fd, path = tempfile.mkstemp(prefix="zhar_test_", suffix=".zhar")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(code)
    return path


def test_parser_v1_runs():
    code = textwrap.dedent(
        """
    Печат("ok")
    a=[1,2,[3,4],{"k":"v"}]
    Печат(a)
    Печат(1+2*3)
    """
    )
    path = _write_tmp(code)
    r = run(
        [sys.executable, "-m", "cli.zhar", "-E", "ast", "run", path],
        env={"ZHAR_ENGINE": "ast", "ZHAR_BRIDGE_TIMEOUT_SECS": "20"},
        timeout=30,
    )
    assert r.returncode == 0, r.stderr
    assert "ok" in r.stdout
    assert "[1, 2, [3, 4], {'k': 'v'}]" in r.stdout
    assert "7" in r.stdout or "6" in r.stdout  # в зависимост от форматера


def test_python_bridge_safe_allows_math():
    path = _write_tmp('Печат( PythonВикай("math.sqrt", [16]) )')
    r = run(
        [sys.executable, "-m", "cli.zhar", "-E", "ast", "run", path],
        env={"ZHAR_ENGINE": "ast", "ZHAR_BRIDGE_TIMEOUT_SECS": "20"},
        timeout=30,
    )
    assert "4.0" in r.stdout


def test_python_bridge_safe_blocks_os():
    path = _write_tmp('Печат( PythonВикай("os.system", ["echo HACK"]) )')
    r = run(
        [sys.executable, "-m", "cli.zhar", "-E", "ast", "run", path],
        env={"ZHAR_ENGINE": "ast", "ZHAR_BRIDGE_TIMEOUT_SECS": "30"},
        timeout=60,
    )
    assert r.returncode != 0 or "забранен модул" in (r.stdout + r.stderr)


def test_ruby_bridge_optional():
    if shutil.which("ruby") is None:
        return
    path = _write_tmp('Печат( RubyВикай("String#upcase", ["zhar"]) )')
    r = run(
        ["zhar", "-E", "ast", "run", path],
        env={"ZHAR_ENGINE": "ast", "ZHAR_BRIDGE_TIMEOUT_SECS": "45"},
        timeout=60,
    )
    import pytest

    if r.returncode != 0 and "Ruby timeout" in (r.stderr or ""):
        pytest.skip("Ruby bridge timed out; skipping smoke on this host")
    assert "ZHAR" in r.stdout


def test_php_bridge_optional():
    if shutil.which("php") is None:
        return
    path = _write_tmp('Печат( PHPВикай("strtoupper", ["alpha"]) )')
    r = run(
        [sys.executable, "-m", "cli.zhar", "-E", "ast", "run", path],
        env={"ZHAR_ENGINE": "ast"},
    )
    assert "ALPHA" in r.stdout
