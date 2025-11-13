#!/usr/bin/env python3
"""
Скрипт за разширяване на golden файловете от examples/ директорията.

Избира най-добрите примери и ги копира в examples/golden/ като golden файлове.
"""

import shutil
from pathlib import Path
from typing import List, Tuple

# Директории
EXAMPLES_DIR = Path(__file__).parent.parent / "examples"
GOLDEN_DIR = EXAMPLES_DIR / "golden"

# Приоритетни категории за golden файлове
PRIORITY_CATEGORIES = [
    "basic",           # Основни примери
    "quickstart",      # Quick start примери
    "tutorial",        # Tutorial примери
    "1.9.1",          # Стабилни версии
    "golden",         # Вече съществуващи golden файлове
]

# Файлове за изключване (backup, autofix, etc.)
EXCLUDE_PATTERNS = [
    ".backup",
    ".autofix",
    "_backup",
    "_old",
    "test_",
]

# Минимален размер на файла (байтове) - прекалено малки файлове не са полезни
MIN_FILE_SIZE = 20

# Максимален размер на файла (байтове) - прекалено големи файлове не са подходящи за golden
MAX_FILE_SIZE = 10000


def should_include_file(file_path: Path) -> bool:
    """Проверява дали файлът трябва да бъде включен като golden файл."""
    # Проверка за изключващи patterns
    for pattern in EXCLUDE_PATTERNS:
        if pattern in file_path.name:
            return False
    
    # Проверка за размер
    try:
        size = file_path.stat().st_size
        if size < MIN_FILE_SIZE or size > MAX_FILE_SIZE:
            return False
    except OSError:
        return False
    
    # Проверка за валиден .zhar файл
    if not file_path.suffix == ".zhar":
        return False
    
    return True


def get_priority_score(file_path: Path) -> int:
    """Връща приоритетен score за файл (по-висок = по-добър)."""
    score = 0
    
    # Приоритет по категория
    parts = file_path.parts
    for i, category in enumerate(PRIORITY_CATEGORIES):
        if category in parts:
            score += (len(PRIORITY_CATEGORIES) - i) * 10
            break
    
    # Бонус за прости имена
    name = file_path.stem
    if name in ["hello", "world", "basic", "simple", "test", "demo"]:
        score += 5
    
    # Бонус за малки файлове (по-лесни за тестване)
    try:
        size = file_path.stat().st_size
        if size < 500:
            score += 3
        elif size < 1000:
            score += 1
    except OSError:
        pass
    
    return score


def find_candidate_files() -> List[Tuple[Path, int]]:
    """Намира всички кандидат файлове и ги сортира по приоритет."""
    candidates = []
    
    if not EXAMPLES_DIR.exists():
        print(f"❌ Examples директория не съществува: {EXAMPLES_DIR}")
        return candidates
    
    for zhar_file in EXAMPLES_DIR.rglob("*.zhar"):
        if should_include_file(zhar_file):
            score = get_priority_score(zhar_file)
            candidates.append((zhar_file, score))
    
    # Сортиране по score (descending)
    candidates.sort(key=lambda x: x[1], reverse=True)
    
    return candidates


def generate_golden_name(source_path: Path) -> str:
    """Генерира име за golden файл от source пътя."""
    # Вземи относителен път от examples/
    try:
        rel_path = source_path.relative_to(EXAMPLES_DIR)
    except ValueError:
        rel_path = source_path
    
    # Премахни директории и запази само името
    name = rel_path.stem
    
    # Ако има директории, добави ги като префикс
    if len(rel_path.parts) > 1:
        # Вземи последните 2 части (директория + файл)
        parts = rel_path.parts[-2:]
        name = "_".join(parts)
    
    # Ограничи дължината
    if len(name) > 50:
        name = name[:50]
    
    # Увери се че няма двойно разширение
    if name.endswith('.zhar'):
        name = name[:-5]
    
    return f"{name}.zhar"


def copy_to_golden(source_path: Path, target_name: str) -> bool:
    """Копира файл в golden директорията."""
    if not GOLDEN_DIR.exists():
        GOLDEN_DIR.mkdir(parents=True, exist_ok=True)
    
    target_path = GOLDEN_DIR / target_name
    
    # Ако файлът вече съществува, пропусни
    if target_path.exists():
        return False
    
    try:
        shutil.copy2(source_path, target_path)
        return True
    except Exception as e:
        print(f"❌ Грешка при копиране на {source_path}: {e}")
        return False


def main():
    """Главна функция."""
    print("🔍 Търсене на кандидат файлове за golden...")
    
    candidates = find_candidate_files()
    print(f"✅ Намерени {len(candidates)} кандидат файла")
    
    # Вземи текущите golden файлове
    existing_golden = set()
    if GOLDEN_DIR.exists():
        existing_golden = {f.name for f in GOLDEN_DIR.glob("*.zhar")}
    
    print(f"📊 Текущи golden файлове: {len(existing_golden)}")
    
    # Цел: 50+ golden файла
    target_count = 50
    needed = max(0, target_count - len(existing_golden))
    
    print(f"🎯 Цел: {target_count} golden файла")
    print(f"📈 Нужни: {needed} нови файла")
    
    if needed == 0:
        print("✅ Вече има достатъчно golden файлове!")
        return
    
    # Копирай най-добрите кандидати
    copied = 0
    skipped = 0
    
    for source_path, score in candidates:
        if copied >= needed:
            break
        
        target_name = generate_golden_name(source_path)
        
        # Проверка за дубликати
        if target_name in existing_golden:
            skipped += 1
            continue
        
        if copy_to_golden(source_path, target_name):
            print(f"✅ Копиран: {source_path.name} → {target_name} (score: {score})")
            copied += 1
            existing_golden.add(target_name)
        else:
            skipped += 1
    
    print(f"\n📊 Резултат:")
    print(f"   ✅ Копирани: {copied}")
    print(f"   ⏭️  Пропуснати: {skipped}")
    
    # Финален брой
    final_count = len(list(GOLDEN_DIR.glob("*.zhar"))) if GOLDEN_DIR.exists() else 0
    print(f"   📦 Общо golden файлове: {final_count}")
    
    if final_count >= target_count:
        print(f"✅ Постигната цел от {target_count}+ golden файла!")
    else:
        print(f"⚠️  Остава {target_count - final_count} файла до целта")


if __name__ == "__main__":
    main()

