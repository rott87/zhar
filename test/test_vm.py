import pathlib, subprocess, sys

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True)

def test_hello():
    here = pathlib.Path(__file__).resolve().parents[1]
    f = here / "examples" / "hello.zhar"
    out = run([sys.executable, "-m", "cli.zhar", "run", str(f)])
    assert "Здравей" in out.stdout
