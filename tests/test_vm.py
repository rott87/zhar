import pathlib
import subprocess
import sys


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True)


def test_hello():
    root = pathlib.Path(__file__).resolve().parents[1]
    f = root / "examples" / "hello.zhar"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text('Печат("Здравей")\n', encoding="utf-8")
    # Use python -m cli.zhar run instead of zhar command
    out = run([sys.executable, "-m", "cli.zhar", "run", str(f)])
    assert "Здравей" in out.stdout
