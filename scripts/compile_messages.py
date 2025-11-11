#!/usr/bin/env python3
"""
Компилира PO файловете в MO файлове за използване от gettext.

Този скрипт компилира всички .po файлове в locales/ директорията
в съответните .mo файлове.
"""

import os
import subprocess
import sys
from pathlib import Path

def compile_po_files():
    """Компилира всички PO файлове в MO файлове."""
    project_root = Path(__file__).parent.parent
    locales_dir = project_root / "locales"
    
    if not locales_dir.exists():
        print(f"❌ Директорията {locales_dir} не съществува!")
        return 1
    
    # Проверка за msgfmt
    try:
        result = subprocess.run(["msgfmt", "--version"], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ msgfmt не е наличен. Инсталирайте gettext:")
            print("   Ubuntu/Debian: sudo apt-get install gettext")
            print("   macOS: brew install gettext")
            return 1
    except FileNotFoundError:
        print("❌ msgfmt не е наличен. Инсталирайте gettext:")
        print("   Ubuntu/Debian: sudo apt-get install gettext")
        print("   macOS: brew install gettext")
        return 1
    
    # Намери всички PO файлове
    po_files = list(locales_dir.rglob("*.po"))
    
    if not po_files:
        print(f"⚠️  Няма намерени PO файлове в {locales_dir}")
        return 0
    
    print(f"📦 Намерени {len(po_files)} PO файла")
    print("=" * 60)
    
    success_count = 0
    error_count = 0
    
    for po_file in po_files:
        # Определи съответния MO файл
        mo_file = po_file.with_suffix('.mo')
        
        try:
            # Компилирай PO файла
            result = subprocess.run(
                ["msgfmt", "-o", str(mo_file), str(po_file)],
                capture_output=True,
                text=True,
                check=True
            )
            
            print(f"✅ Компилиран: {po_file.relative_to(project_root)} → {mo_file.name}")
            success_count += 1
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Грешка при компилиране на {po_file.name}:")
            if e.stderr:
                print(f"   {e.stderr.strip()}")
            error_count += 1
        except Exception as e:
            print(f"❌ Неочаквана грешка при {po_file.name}: {e}")
            error_count += 1
    
    print("=" * 60)
    print(f"📊 Резултати: {success_count} успешни, {error_count} грешки")
    
    if error_count > 0:
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(compile_po_files())

