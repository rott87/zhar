#!/usr/bin/env python3
"""
CLI интерфейс за Definition of Done проверки
"""

import sys
import argparse
import json
from pathlib import Path

from .dod_checker import DoDChecker


def cmd_check(args):
    """Проверка на DoD критерии"""
    checker = DoDChecker(
        crash_free_threshold=args.crash_free_threshold,
        error_budget_percent=args.error_budget_percent,
        p95_latency_threshold_ms=args.p95_latency_threshold,
        cpu_budget_mb=args.cpu_budget,
        ram_budget_mb=args.ram_budget,
        unit_coverage_target=args.unit_coverage,
        critical_coverage_target=args.critical_coverage,
    )

    if args.category:
        # Проверка на конкретна категория
        if args.category == "stability":
            result = checker.check_stability()
        elif args.category == "efficiency":
            result = checker.check_efficiency()
        elif args.category == "code_quality":
            result = checker.check_code_quality()
        elif args.category == "schema_compatibility":
            result = checker.check_schema_compatibility()
        else:
            print(f"❌ Непозната категория: {args.category}")
            sys.exit(1)

        print(f"{'✅' if result.passed else '❌'} {result.category.upper()}: {result.passed}")
        if result.message:
            print(f"   {result.message}")
        if args.verbose:
            print(json.dumps(result.details, indent=2, ensure_ascii=False, default=str))
    else:
        # Проверка на всички критерии
        results = checker.check_all()
        overall_passed = checker.is_dod_compliant()

        print(f"{'✅' if overall_passed else '❌'} Definition of Done: {overall_passed}")
        print()

        for category, result in results.items():
            status = "✅" if result.passed else "❌"
            print(f"{status} {category.upper()}: {result.passed}")
            if result.message:
                print(f"   {result.message}")

        if args.verbose:
            print("\nДетайли:")
            for category, result in results.items():
                print(f"\n{category.upper()}:")
                print(json.dumps(result.details, indent=2, ensure_ascii=False, default=str))

        if args.output:
            checker.generate_report(Path(args.output))
            print(f"\n✅ Отчетът е запазен в {args.output}")

        sys.exit(0 if overall_passed else 1)


def main():
    """Главна функция"""
    parser = argparse.ArgumentParser(description="Definition of Done Checker")
    subparsers = parser.add_subparsers(dest="command", help="Команди")

    # Check команда
    check_parser = subparsers.add_parser("check", help="Проверка на DoD критерии")
    check_parser.add_argument("--category", choices=["stability", "efficiency", "code_quality", "schema_compatibility"], help="Категория за проверка")
    check_parser.add_argument("--crash-free-threshold", type=float, default=99.9, help="Crash-free rate threshold (default: 99.9)")
    check_parser.add_argument("--error-budget-percent", type=float, default=0.1, help="Error budget percent (default: 0.1)")
    check_parser.add_argument("--p95-latency-threshold", type=float, default=100.0, help="P95 latency threshold in ms (default: 100.0)")
    check_parser.add_argument("--cpu-budget", type=float, default=512.0, help="CPU budget in MB (default: 512.0)")
    check_parser.add_argument("--ram-budget", type=float, default=1024.0, help="RAM budget in MB (default: 1024.0)")
    check_parser.add_argument("--unit-coverage", type=float, default=70.0, help="Unit coverage target (default: 70.0)")
    check_parser.add_argument("--critical-coverage", type=float, default=90.0, help="Critical paths coverage target (default: 90.0)")
    check_parser.add_argument("--output", help="Файл за запазване на отчета")
    check_parser.add_argument("--verbose", "-v", action="store_true", help="Подробен изход")

    args = parser.parse_args()

    if args.command == "check":
        cmd_check(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

