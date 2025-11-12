#!/usr/bin/env python3
"""
Скрипт за автоматично генериране и публикуване на BG/EN документация на stdlib.

Използване:
    python scripts/generate_and_publish_docs.py [--publish] [--site-path PATH]

Опции:
    --publish: Публикува документацията на сайт (copy to site path)
    --site-path: Път към публичния сайт (default: docs.zhar.bg)
"""

import argparse
import shutil
import subprocess
from pathlib import Path
import sys
import os

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def generate_docs():
    """Генерира BG/EN документация на stdlib."""
    print("🔍 Генериране на BG/EN документация на stdlib...")
    
    from tools.stdlib_doc_generator import StdlibDocGenerator
    
    generator = StdlibDocGenerator(root_path=str(project_root))
    generator.generate_docs()
    generator.generate_json_metadata()
    
    print("✅ Документация генерирана успешно!")
    return True


def publish_docs(site_path: str):
    """Публикува документацията на публичен сайт."""
    docs_path = project_root / "docs" / "stdlib"
    site_docs_path = Path(site_path) / "stdlib"
    
    if not docs_path.exists():
        print(f"❌ Документацията не съществува: {docs_path}")
        return False
    
    print(f"📤 Публикуване на документацията в {site_docs_path}...")
    
    # Създаваме директорията ако не съществува
    site_docs_path.mkdir(parents=True, exist_ok=True)
    
    # Копираме документацията
    try:
        # Копираме BG документация
        bg_source = docs_path / "bg"
        bg_dest = site_docs_path / "bg"
        if bg_source.exists():
            if bg_dest.exists():
                shutil.rmtree(bg_dest)
            shutil.copytree(bg_source, bg_dest)
            print(f"✅ BG документация копирана в {bg_dest}")
        
        # Копираме EN документация
        en_source = docs_path / "en"
        en_dest = site_docs_path / "en"
        if en_source.exists():
            if en_dest.exists():
                shutil.rmtree(en_dest)
            shutil.copytree(en_source, en_dest)
            print(f"✅ EN документация копирана в {en_dest}")
        
        # Копираме metadata
        metadata_source = docs_path / "metadata.json"
        metadata_dest = site_docs_path / "metadata.json"
        if metadata_source.exists():
            shutil.copy2(metadata_source, metadata_dest)
            print(f"✅ Metadata копиран в {metadata_dest}")
        
        print(f"✅ Документацията е публикувана в {site_docs_path}")
        return True
        
    except Exception as e:
        print(f"❌ Грешка при публикуване: {e}")
        return False


def main():
    """Главна функция."""
    parser = argparse.ArgumentParser(description="Генериране и публикуване на BG/EN документация на stdlib")
    parser.add_argument("--publish", action="store_true", help="Публикува документацията на сайт")
    parser.add_argument("--site-path", default="docs.zhar.bg", help="Път към публичния сайт")
    parser.add_argument("--build-site", action="store_true", help="Генерира статичен сайт с MkDocs")
    
    args = parser.parse_args()
    
    # Генерираме документацията
    if not generate_docs():
        print("❌ Грешка при генериране на документацията")
        return 1
    
    # Генерираме статичен сайт ако е поискано
    if args.build_site:
        print("\n🌐 Генериране на статичен сайт с MkDocs...")
        try:
            import subprocess
            import sys
            
            # Проверяваме дали mkdocs е инсталиран
            result = subprocess.run(
                [sys.executable, "-m", "mkdocs", "--version"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                print("✅ MkDocs е наличен, генериране на статичен сайт...")
                # Генерираме статичен сайт
                subprocess.run(
                    [sys.executable, "-m", "mkdocs", "build", "--site-dir", "site"],
                    check=False,
                    timeout=300
                )
                print("✅ Статичен сайт генериран в site/")
            else:
                print("⚠️  MkDocs не е наличен. За да инсталирате:")
                print("   pip install mkdocs-material mkdocs-minify-plugin mkdocs-git-revision-date-localized-plugin pymdown-extensions")
        except Exception as e:
            print(f"⚠️  Грешка при опит за генериране на сайт: {e}")
            print("💡 Документацията е генерирана, но генерирането на сайт изисква MkDocs.")
    
    # Публикуваме документацията ако е поискано
    if args.publish:
        if not publish_docs(args.site_path):
            print("❌ Грешка при публикуване на документацията")
            return 1
    
    print("✨ Процесът по генериране и публикуване завършен.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

