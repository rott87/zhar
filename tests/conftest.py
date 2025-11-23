import pytest


def pytest_collection_modifyitems(items):
    """Маркира всички тестове като stable по подразбиране."""
    for item in items:
        if "stable" in item.keywords or "unstable" in item.keywords:
            continue
        item.add_marker(pytest.mark.stable)











