#!/usr/bin/env python3
"""Minimal CLI front-end: `zhar pkg` commands (build, install)."""

import argparse
import importlib
import subprocess
import sys
from pathlib import Path

PKG_DIR = Path(__file__).parent


def cmd_build(args):
    import zhar_packager

    # Reconstruct argument list for packager
    packager_args = [
        "--src",
        args.src,
        "--name",
        args.name or "",
        "--version",
        args.version,
        "--compat",
        args.compat,
        "--entry",
        args.entry,
        "--description",
        args.description,
        "--dest",
        args.dest,
    ]
    if args.install:
        packager_args.append("--install")
    zhar_packager.main(cli_args=packager_args)


def cmd_install(args):
    store_dir = Path.home() / ".zhar" / "packages"
    store_dir.mkdir(parents=True, exist_ok=True)
    dest = store_dir / Path(args.archive).name
    dest.write_bytes(Path(args.archive).read_bytes())
    print(f"[ok] Installed {dest}")


def main():
    parser = argparse.ArgumentParser(
        prog="zhar pkg", description="Zhar package manager"
    )
    sub = parser.add_subparsers(dest="command")

    pbuild = sub.add_parser("build", help="Build a .zharc package")
    pbuild.add_argument("--src", required=True)
    pbuild.add_argument("--name")
    pbuild.add_argument("--version", default="0.1.0")
    pbuild.add_argument("--compat", default=">=1.0,<2.0")
    pbuild.add_argument("--entry", default="prelude.zhar")
    pbuild.add_argument("--description", default="A Zhar library")
    pbuild.add_argument("--dest", default="./")
    pbuild.add_argument("--install", action="store_true")
    pbuild.set_defaults(func=cmd_build)

    pinst = sub.add_parser("install", help="Install .zharc locally")
    pinst.add_argument("archive")
    pinst.set_defaults(func=cmd_install)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
