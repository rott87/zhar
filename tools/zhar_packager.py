#!/usr/bin/env python3
"""
Zhar Packager – build a .zharc archive from a source directory.

TOML‑aware version (uses tomllib or toml).
"""
import argparse
import os
import shutil
import sys
import tempfile
import textwrap
import zipfile
from pathlib import Path
from typing import Dict

# ---------- TOML loader ----------
try:
    import tomllib  # Python 3.11+

    def load_toml(path: Path):
        with open(path, "rb") as f:
            return tomllib.load(f)

except ModuleNotFoundError:
    try:
        import toml as tomllib  # type: ignore
    except ImportError:
        sys.exit("[error] Install 'toml' package: pip install toml")

    def load_toml(path: Path):
        with open(path, "r", encoding="utf-8") as f:
            return tomllib.load(f)


MANIFEST_TEMPLATE = textwrap.dedent(
    """        name = "{name}"
    version = "{version}"
    compat = "{compat}"
    entrypoint = "{entrypoint}"
    description = "{description}"
"""
)


def build_manifest(dst: Path, fields: Dict[str, str]):
    (dst / "manifest.toml").write_text(
        MANIFEST_TEMPLATE.format(**fields), encoding="utf-8"
    )


def copy_tree(src: Path, dst: Path):
    for root, _, files in os.walk(src):
        rel_root = Path(root).relative_to(src)
        for f in files:
            (dst / rel_root).mkdir(parents=True, exist_ok=True)
            shutil.copy2(Path(root) / f, dst / rel_root / f)


def create_archive(src: Path, out_path: Path):
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(src):
            for f in files:
                fp = Path(root) / f
                zf.write(fp, fp.relative_to(src))


def main(cli_args=None):
    p = argparse.ArgumentParser(
        prog="zhar_packager", description="Build .zharc package"
    )
    p.add_argument("--src", required=True)
    p.add_argument("--name")
    p.add_argument("--version", default="0.1.0")
    p.add_argument("--compat", default=">=1.0,<2.0")
    p.add_argument("--entry", default="prelude.zhar")
    p.add_argument("--description", default="A Zhar library")
    p.add_argument("--dest", default="./")
    p.add_argument("--install", action="store_true")
    args = p.parse_args(cli_args)

    src_dir = Path(args.src).resolve()
    if not src_dir.is_dir():
        sys.exit(f"Source directory {src_dir} does not exist")

    dest_dir = Path(args.dest).resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        build_dir = Path(tmp)
        copy_tree(src_dir, build_dir)
        manifest_path = build_dir / "manifest.toml"
        if not manifest_path.exists():
            if not args.name:
                sys.exit("--name is required when manifest.toml is absent")
            build_manifest(
                build_dir,
                dict(
                    name=args.name,
                    version=args.version,
                    compat=args.compat,
                    entrypoint=args.entry,
                    description=args.description,
                ),
            )
        manifest = load_toml(manifest_path)
        name = manifest.get("name", args.name or "pkg")
        version = manifest.get("version", args.version)
        out_path = dest_dir / f"{name}-{version}.zharc"
        create_archive(build_dir, out_path)
        print(f"[ok] Built {out_path}")
    if args.install:
        os.system(f"zhar pkg install {out_path}")


if __name__ == "__main__":
    main()
