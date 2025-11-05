#!/usr/bin/env python3
"""
Zhar Packager – build a .zharc archive from a source directory.

Usage (basic):
    python zhar_packager.py --src ./math_pkg \
                           --name math \
                           --version 1.0.0 \
                           --compat ">=1.0,<2.0" \
                           --entry prelude.zhar

A file math-1.0.0.zharc will be generated in the current directory.

Advanced:
    - Provide an existing manifest.toml in --src to override CLI flags.
    - Add --dest ./dist to place the archive elsewhere.
    - Use --install to call `zhar pkg install` after build.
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

MANIFEST_TEMPLATE = textwrap.dedent(
    """\
    name = "{name}"
    version = "{version}"
    compat = "{compat}"
    entrypoint = "{entrypoint}"
    description = "{description}"
    """
)


def build_manifest(dst: Path, fields: Dict[str, str]) -> None:
    """Create manifest.toml in *dst* directory with *fields*."""
    manifest_path = dst / "manifest.toml"
    manifest_str = MANIFEST_TEMPLATE.format(**fields)
    manifest_path.write_text(manifest_str, encoding="utf-8")


def copy_tree(src: Path, dst: Path) -> None:
    for root, _, files in os.walk(src):
        rel_root = Path(root).relative_to(src)
        for file in files:
            target_dir = dst / rel_root
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(Path(root) / file, target_dir / file)


def create_archive(src_dir: Path, out_path: Path) -> None:
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(src_dir):
            for file in files:
                full = Path(root) / file
                zf.write(full, full.relative_to(src_dir))


def main(cli_args=None) -> None:
    parser = argparse.ArgumentParser(description="Build a .zharc package")
    parser.add_argument(
        "--src", required=True, help="Source directory with .zhar files"
    )
    parser.add_argument(
        "--name", help="Package name (overridden if manifest.toml exists)"
    )
    parser.add_argument("--version", default="0.1.0", help="Package version")
    parser.add_argument(
        "--compat", default=">=1.0,<2.0", help="Core compatibility range"
    )
    parser.add_argument("--entry", default="prelude.zhar", help="Entrypoint filename")
    parser.add_argument(
        "--description", default="A Zhar library", help="Short description"
    )
    parser.add_argument("--dest", default="./", help="Output directory for archive")
    parser.add_argument(
        "--install", action="store_true", help="Install package after build"
    )

    args = parser.parse_args(args=cli_args)

    src_dir = Path(args.src).resolve()
    if not src_dir.is_dir():
        sys.exit(f"Source directory {src_dir} does not exist")

    dest_dir = Path(args.dest).resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)

    # Prepare temp build dir
    with tempfile.TemporaryDirectory() as tmp:
        build_dir = Path(tmp)
        copy_tree(src_dir, build_dir)

        manifest_in_src = build_dir / "manifest.toml"
        if manifest_in_src.exists():
            # Respect existing manifest, but warn if CLI overrides
            print("[info] Using existing manifest.toml from source directory")
        else:
            if not args.name:
                sys.exit("--name is required when manifest.toml is absent")
            build_manifest(
                build_dir,
                {
                    "name": args.name,
                    "version": args.version,
                    "compat": args.compat,
                    "entrypoint": args.entry,
                    "description": args.description,
                },
            )

        # Read manifest to decide archive name
        import configparser

        cp = configparser.ConfigParser()
        cp.read(build_dir / "manifest.toml", encoding="utf-8")
        name = cp["DEFAULT"].get("name", args.name or "pkg")
        version = cp["DEFAULT"].get("version", args.version)

        archive_name = f"{name}-{version}.zharc"
        out_path = dest_dir / archive_name
        create_archive(build_dir, out_path)
        print(f"[ok] Built {out_path}")

    if args.install:
        print("[info] Installing package…")
        os.system(f"zhar pkg install {out_path}")


if __name__ == "__main__":
    main()
