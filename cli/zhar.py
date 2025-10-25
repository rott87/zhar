import argparse
from core.runtime import run_file, run_source

def main() -> None:
    p = argparse.ArgumentParser(prog="zhar", description="ЖАР CLI")
    p.add_argument("file", nargs="?", help="Изпълни .zhar файл")
    p.add_argument("-e", "--eval", dest="code",
                   help="Изпълни подаден код, напр. -e 'Печат(\"OK\")'")
    p.add_argument("-v", "--version", action="version", version="zhar 0.1.4")
    args = p.parse_args()

    if args.code:
        run_source(args.code)
        return
    if args.file:
        run_file(args.file)
        return
    p.print_help()

if __name__ == "__main__":
    main()
