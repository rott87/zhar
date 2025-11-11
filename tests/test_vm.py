import pathlib
import subprocess
import sys


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True)


def test_hello():
    """Test hello.zhar example from examples/ directory."""
    root = pathlib.Path(__file__).resolve().parents[1]
    # Използвай съществуващия файл от examples/ или examples/golden/
    hello_files = [
        root / "examples" / "hello.zhar",
        root / "examples" / "golden" / "hello_world.zhar",
        root / "examples" / "examples" / "hello.zhar",
    ]
    
    hello_file = None
    for f in hello_files:
        if f.exists():
            hello_file = f
            break
    
    # Ако няма съществуващ файл, създай в examples/
    if hello_file is None:
        hello_file = root / "examples" / "hello.zhar"
        hello_file.parent.mkdir(parents=True, exist_ok=True)
        hello_file.write_text('печат("Здравей")\n', encoding="utf-8")
    
    # Use python -m cli.zhar run instead of zhar command
    out = run([sys.executable, "-m", "cli.zhar", "run", str(hello_file)])
    assert "Здравей" in out.stdout
