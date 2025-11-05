# Zhar Package Manager (starter)

This bundle contains:

* `zhar_packager.py` – build tool for .zharc archives
* `cli.py` – minimal `zhar pkg` front‑end (build & install)
* `examples/math_pkg/` – sample math library with ready‑made `math-1.0.0.zharc`

## Quick start

```bash
# Build your own package
python zhar_packager.py --src examples/math_pkg --name math --version 1.0.0 --compat ">=1.0,<2.0" --dest ./dist

# Install a package
python cli.py install dist/math-1.0.0.zharc
```
