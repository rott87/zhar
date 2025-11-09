#!/usr/bin/env python3
"""
Валидатор за YAML файлове в ЖАР проекта
"""
import yaml
import sys
from pathlib import Path

def validate_yaml_file(file_path):
    """Валидира YAML файл и показва детайлна информация за грешките"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Валидиране на синтаксиса
        yaml.safe_load(content)
        print(f"✅ {file_path}: YAML синтаксисът е правилен")
        return True
        
    except yaml.YAMLError as e:
        print(f"❌ {file_path}: YAML грешка")
        print(f"   Детайли: {e}")
        if hasattr(e, 'problem_mark'):
            mark = e.problem_mark
            print(f"   Ред: {mark.line + 1}, Колона: {mark.column + 1}")
        return False
        
    except Exception as e:
        print(f"❌ {file_path}: Неочаквана грешка: {e}")
        return False

def main():
    """Основна функция за валидиране"""
    import glob
    
    # Намери всички YAML файлове в workflows папката
    yaml_files = glob.glob('.github/workflows/*.yml') + glob.glob('.github/workflows/*.yaml')
    
    if not yaml_files:
        yaml_files = ['.github/workflows/zhar-ci.yml']  # fallback
    
    print("🔍 Валидиране на YAML файлове в ЖАР проекта...")
    print("=" * 50)
    
    all_valid = True
    for yaml_file in yaml_files:
        if Path(yaml_file).exists():
            if not validate_yaml_file(yaml_file):
                all_valid = False
        else:
            print(f"⚠️ {yaml_file}: Файлът не съществува")
    
    print("=" * 50)
    if all_valid:
        print("🎉 Всички YAML файлове са валидни!")
        return 0
    else:
        print("❌ Има проблеми с YAML файловете")
        return 1

if __name__ == "__main__":
    sys.exit(main())