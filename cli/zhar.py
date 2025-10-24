# cli/zhar.py
import argparse
from core.runtime import run_file

def main() -> None:
    p = argparse.ArgumentParser(prog="zhar", description="ЖАР CLI")
    p.add_argument("file", nargs="?", help="Изпълни .zhar файл")
    p.add_argument("-V", "--version", action="version", version="zhar 0.1.0")
    args = p.parse_args()

    if args.file:
        run_file(args.file)
        return

    p.print_help()
