"""
Демонстрация на автоматичното докладване на грешки

Показва как системата автоматично докладва грешки и извлича примери.
"""

from zhar_lib import (
    get_error_reporter,
    report_error,
    ExampleExtractor,
    AutomationTools,
)


def demo_error_reporting():
    """Демонстрация на докладване на грешки"""
    print("=" * 60)
    print("ДЕМОНСТРАЦИЯ: Автоматично докладване на грешки")
    print("=" * 60)

    reporter = get_error_reporter()

    # Докладваме различни типове грешки
    print("\n1. Докладване на ValueError:")
    try:
        raise ValueError("Тестова ValueError")
    except Exception as e:
        report = report_error(e, {"demo": "value_error"})
        print(f"   ✅ Докладван: {report.error_type} - {report.message[:50]}")

    print("\n2. Докладване на SyntaxError:")
    try:
        raise SyntaxError("Тестова SyntaxError")
    except Exception as e:
        report = report_error(e, {"demo": "syntax_error"})
        print(f"   ✅ Докладван: {report.error_type} - {report.message[:50]}")

    # Статистика
    print("\n3. Статистика за грешки:")
    stats = reporter.get_error_statistics()
    print(f"   Общо грешки: {stats['total']}")
    print(f"   По тип: {stats.get('by_type', {})}")
    print(f"   По категория: {stats.get('by_category', {})}")

    # Последни грешки
    print("\n4. Последни грешки:")
    recent = reporter.get_recent_errors(limit=3)
    for i, err in enumerate(recent, 1):
        print(f"   {i}. {err.error_type}: {err.message[:50]}")


def demo_example_extraction():
    """Демонстрация на извличане на примери"""
    print("\n" + "=" * 60)
    print("ДЕМОНСТРАЦИЯ: Извличане на примери")
    print("=" * 60)

    extractor = ExampleExtractor()

    # Извличане по ключова дума
    print("\n1. Извличане по ключова дума 'hello':")
    examples = extractor.extract_by_keyword("hello")
    print(f"   Намерени {len(examples)} примери:")
    for ex in examples[:3]:
        print(f"   - {ex}")

    # Извличане по категория
    print("\n2. Извличане по категория 'basic':")
    examples = extractor.extract_by_category("basic")
    print(f"   Намерени {len(examples)} примери:")
    for ex in examples[:3]:
        print(f"   - {ex}")

    # Намиране на подобни примери
    print("\n3. Намиране на подобни примери:")
    code = """
нека х = 5
нека у = 10
нека сума = х + у
печат(сума)
"""
    similar = extractor.extract_similar_examples(code, limit=3)
    print(f"   Намерени {len(similar)} подобни примери:")
    for ex in similar:
        print(f"   - {ex['path']} (подобие: {ex['similarity']:.2f})")


def demo_automation_tools():
    """Демонстрация на автоматизация"""
    print("\n" + "=" * 60)
    print("ДЕМОНСТРАЦИЯ: Автоматизация с примери")
    print("=" * 60)

    automation = AutomationTools()

    # Бърз тест на успешен код
    print("\n1. Бърз тест на успешен код:")
    code_success = """
нека х = 5
нека у = 10
нека сума = х + у
печат(сума)
"""
    result = automation.quick_test(code_success)
    if result.success:
        print("   ✅ Кодът се изпълнява успешно")
        print(f"   Време за изпълнение: {result.execution_time:.4f}s")
        if result.data and "similar_examples" in result.data:
            similar = result.data["similar_examples"]
            print(f"   Намерени {len(similar)} подобни примери")
    else:
        print(f"   ❌ Грешка: {result.error}")

    # Бърз тест на код с грешка
    print("\n2. Бърз тест на код с грешка:")
    code_error = """
нека х = грешка
печат(х)
"""
    result = automation.quick_test(code_error)
    if not result.success:
        print(f"   ❌ Грешка: {result.error[:100]}")
        if result.data:
            if "error_analysis" in result.data:
                analysis = result.data["error_analysis"]
                print(f"   Категория: {analysis.get('error_type', 'Unknown')}")
                suggestions = analysis.get("suggestions", [])
                if suggestions:
                    print("   Предложения:")
                    for sug in suggestions[:3]:
                        print(f"     - {sug}")
            if "similar_examples" in result.data:
                similar = result.data["similar_examples"]
                print(f"   Намерени {len(similar)} подобни примери за решаване")


def demo_full_integration():
    """Пълна демонстрация на интеграцията"""
    print("\n" + "=" * 60)
    print("ДЕМОНСТРАЦИЯ: Пълна интеграция")
    print("=" * 60)

    automation = AutomationTools()
    reporter = get_error_reporter()

    # Тест на код
    code = """
нека х = 5
нека у = 10
нека сума = х + у
печат(сума)
"""
    print("\n1. Тест на код:")
    result = automation.quick_test(code)

    if result.success:
        print("   ✅ Успешно изпълнение")
        if result.data:
            metrics = result.data.get("metrics", {})
            perf = result.data.get("performance", {})
            print(f"   Statements: {metrics.get('statements', 0)}")
            print(f"   Execution time: {perf.get('execution_time', 0):.4f}s")
    else:
        print(f"   ❌ Грешка: {result.error}")

    # Проверка на докладите
    print("\n2. Проверка на докладите:")
    stats = reporter.get_error_statistics()
    print(f"   Общо докладвани грешки: {stats['total']}")
    if stats['total'] > 0:
        print(f"   Последни грешки:")
        recent = reporter.get_recent_errors(limit=3)
        for i, err in enumerate(recent, 1):
            print(f"     {i}. {err.error_type}: {err.message[:50]}")


if __name__ == "__main__":
    demo_error_reporting()
    demo_example_extraction()
    demo_automation_tools()
    demo_full_integration()

    print("\n" + "=" * 60)
    print("✅ Демонстрацията завърши успешно!")
    print("=" * 60)

