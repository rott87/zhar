#!/usr/bin/env python3
'''
Автоматичен скрипт за обновяване на документацията
Може да се използва в CI/CD или преди commit
'''
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from tools.doc_generator import DocGenerator

def main():
    print("🔄 Стартиране на автоматично обновяване на документацията...")
    
    generator = DocGenerator()
    
    try:
        # Синхронизираме README
        generator.sync_readme_with_generated_content()
        
        # Синхронизираме Wiki
        generator.sync_wiki_pages()
        
        print("✅ Документацията е обновена успешно!")
        print("💡 Tip: Добавете това като git hook или в CI/CD pipeline")
        
    except Exception as e:
        print(f"❌ Грешка при обновяване: {e}")
        return 1
        
    return 0

if __name__ == "__main__":
    exit(main())
