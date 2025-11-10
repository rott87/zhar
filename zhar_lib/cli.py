#!/usr/bin/env python3
"""
CLI интерфейс за ЖАР Библиотека
"""

import sys
import argparse
import json
from pathlib import Path

from .examples import ExamplesLibrary
from .errors import ErrorAnalyzer
from .analysis import CodeAnalyzer
from .automation import AutomationTools


def cmd_examples(args):
    """Команди за примери"""
    examples = ExamplesLibrary()

    if args.action == "list":
        if args.category:
            ex_list = examples.list_examples(args.category)
        else:
            ex_list = examples.list_examples()
        for ex in ex_list:
            print(ex)

    elif args.action == "info":
        info = examples.get_example_info(args.path)
        print(json.dumps(info, indent=2, ensure_ascii=False))

    elif args.action == "run":
        result = examples.run_example(args.path)
        if result["success"]:
            print(f"✅ Успешно изпълнение: {result.get('result')}")
        else:
            print(f"❌ Грешка: {result.get('error')}")

    elif args.action == "search":
        results = examples.search_examples(args.query)
        for ex in results:
            print(ex)

    elif args.action == "categories":
        categories = examples.get_categories()
        for cat in categories:
            print(cat)


def cmd_analyze(args):
    """Команди за анализ"""
    analyzer = CodeAnalyzer()

    if args.file:
        result = analyzer.analyze_file(args.file)
    else:
        code = sys.stdin.read()
        result = analyzer.analyze_code(code)

    if result.get("success"):
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"❌ Грешка: {result.get('error')}")
        sys.exit(1)


def cmd_test(args):
    """Команди за тестване"""
    automation = AutomationTools()

    if args.examples:
        # Batch тест на примери
        examples = ExamplesLibrary()
        if Path(args.examples).is_dir():
            ex_list = examples.list_examples()
            ex_list = [ex for ex in ex_list if ex.startswith(args.examples)]
        else:
            ex_list = [args.examples]

        results = automation.run_example_batch(ex_list, stop_on_error=args.stop_on_error)
        print(f"Резултати: {results['success']}/{results['total']} успешни")
        if results["errors"] > 0:
            print(f"Грешки: {results['errors']}")
            for r in results["results"]:
                if not r["success"]:
                    print(f"  - {r['path']}: {r.get('error')}")

    elif args.code:
        result = automation.quick_test(args.code)
        if result.success:
            print(f"✅ {result.message}")
        else:
            print(f"❌ {result.message}: {result.error}")


def cmd_report(args):
    """Генериране на отчет"""
    automation = AutomationTools()
    report = automation.generate_report(args.output)

    if args.output:
        print(f"✅ Отчетът е запазен в {args.output}")
    else:
        print(report)


def main():
    """Главна функция"""
    parser = argparse.ArgumentParser(description="ЖАР Библиотека - CLI")
    subparsers = parser.add_subparsers(dest="command", help="Команди")

    # Examples команди
    examples_parser = subparsers.add_parser("examples", help="Работа с примери")
    examples_parser.add_argument("action", choices=["list", "info", "run", "search", "categories"])
    examples_parser.add_argument("--category", help="Категория")
    examples_parser.add_argument("--path", help="Път към пример")
    examples_parser.add_argument("--query", help="Търсена дума")

    # Analyze команди
    analyze_parser = subparsers.add_parser("analyze", help="Анализ на код")
    analyze_parser.add_argument("--file", help="Файл за анализ")

    # Test команди
    test_parser = subparsers.add_parser("test", help="Тестване")
    test_parser.add_argument("--examples", help="Примери за тест")
    test_parser.add_argument("--code", help="Код за тест")
    test_parser.add_argument("--stop-on-error", action="store_true", help="Спиране при грешка")

    # Report команди
    report_parser = subparsers.add_parser("report", help="Генериране на отчет")
    report_parser.add_argument("--output", help="Файл за запазване")

    args = parser.parse_args()

    if args.command == "examples":
        cmd_examples(args)
    elif args.command == "analyze":
        cmd_analyze(args)
    elif args.command == "test":
        cmd_test(args)
    elif args.command == "report":
        cmd_report(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

