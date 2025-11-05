import pathlib
import subprocess


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def test_print_basic():
    out = run(["zhar", "run", "-e", 'Печат("X")'])
    assert "X" in out.stdout


def test_multi_statements_tmpfile(tmp_path: pathlib.Path):
    f = tmp_path / "m.zhar"
    f.write_text('Печат("A"); Печат("B")\n', encoding="utf-8")
    out = run(["zhar", "run", str(f)])
    assert "A" in out.stdout and "B" in out.stdout


def test_syntax_error():
    r = run(["zhar", "run", "-e", 'Печат("X"'])  # липсва ')'
    assert r.returncode != 0
