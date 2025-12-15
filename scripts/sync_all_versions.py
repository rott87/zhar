#!/usr/bin/env python3
"""
Version synchronization script - Единен източник на версията
Синхронизира версията от pyproject.toml към всички файлове в проекта.

Canonical source: pyproject.toml [project] version
Targets:
- README.md (badges, version references)
- DEVELOPMENT_STATUS.md (version and date)
- CHANGELOG.md (latest version)
- cli/zhar.py (if needed)
"""

import re
import sys
from pathlib import Path
from datetime import datetime
import subprocess
from typing import Optional

def get_version_from_pyproject(pyproject_path: Path) -> Optional[str]:
    """Извлича версията от pyproject.toml"""
    try:
        content = pyproject_path.read_text(encoding='utf-8')
        # Match version = "x.y.z"
        match = re.search(r'version\s*=\s*["\']([^"\']+)["\']', content)
        if match:
            return match.group(1)
    except Exception as e:
        print(f"Error reading {pyproject_path}: {e}", file=sys.stderr)
    return None

def get_git_commit_date() -> str:
    """Връща датата на последния commit в ISO формат"""
    try:
        result = subprocess.run(
            ['git', 'log', '-1', '--format=%ai', '--date=iso'],
            capture_output=True,
            text=True,
            check=True
        )
        date_str = result.stdout.strip()
        # Парсиране на датата и форматиране като YYYY-MM-DD
        try:
            dt = datetime.fromisoformat(date_str.replace(' +', '+').replace(' -', '-'))
            return dt.strftime('%Y-%m-%d')
        except:
            # Fallback: използваме първите 10 символа (YYYY-MM-DD)
            return date_str[:10] if len(date_str) >= 10 else datetime.now().strftime('%Y-%m-%d')
    except Exception:
        # Fallback: текуща дата
        return datetime.now().strftime('%Y-%m-%d')

def update_readme_version(readme_path: Path, version: str) -> bool:
    """Обновява версията в README.md"""
    try:
        content = readme_path.read_text(encoding='utf-8')
        
        # Обновява badge версията
        content = re.sub(
            r'!\[Version\]\(https://img\.shields\.io/static/v1\?label=version&message=[^&]+&color=blue\)',
            f'![Version](https://img.shields.io/static/v1?label=version&message={version}&color=blue)',
            content
        )
        
        # Обновява версията в секцията "Ново в версия X.X.X"
        content = re.sub(
            r'### 🚀 Ново в версия \d+\.\d+\.\d+',
            f'### 🚀 Ново в версия {version}',
            content
        )
        
        readme_path.write_text(content, encoding='utf-8')
        return True
    except Exception as e:
        print(f"Error updating README.md: {e}", file=sys.stderr)
        return False

def update_development_status(dev_status_path: Path, version: str, date: str) -> bool:
    """Обновява версията и датата в DEVELOPMENT_STATUS.md"""
    try:
        content = dev_status_path.read_text(encoding='utf-8')
        
        # Обновява версията
        content = re.sub(
            r'\*\*Версия:\*\*\s*\d+\.\d+\.\d+',
            f'**Версия:** {version}',
            content
        )
        
        # Обновява датата
        content = re.sub(
            r'\*\*Дата:\*\*\s*\d{4}-\d{2}-\d{2}',
            f'**Дата:** {date}',
            content
        )
        
        # Добавя секция "Last updated" ако не съществува
        if 'Last updated' not in content and 'Последно обновен' not in content:
            # Добавя след първия ред
            lines = content.split('\n')
            if len(lines) > 0:
                # Добавя след датата
                for i, line in enumerate(lines):
                    if '**Дата:**' in line:
                        lines.insert(i + 1, f'**Последно обновен:** {date} (commit date)')
                        break
                content = '\n'.join(lines)
        
        dev_status_path.write_text(content, encoding='utf-8')
        return True
    except Exception as e:
        print(f"Error updating DEVELOPMENT_STATUS.md: {e}", file=sys.stderr)
        return False

def update_changelog_version(changelog_path: Path, version: str) -> bool:
    """Обновява версията в CHANGELOG.md (ако има [Unreleased] секция)"""
    try:
        content = changelog_path.read_text(encoding='utf-8')
        
        # Проверява дали вече има тази версия
        if f'## [{version}]' in content:
            print(f"  CHANGELOG.md: Version {version} already exists")
            return True
        
        # Не променяме CHANGELOG.md автоматично - той се обновява ръчно при release
        # Само проверяваме дали версията е спомената
        print(f"  CHANGELOG.md: Version {version} check (manual update required)")
        return True
    except Exception as e:
        print(f"Error checking CHANGELOG.md: {e}", file=sys.stderr)
        return False

def main():
    """Главна функция"""
    project_root = Path(__file__).parent.parent
    
    # Canonical source
    pyproject_path = project_root / "pyproject.toml"
    
    # Target files
    readme_path = project_root / "README.md"
    dev_status_path = project_root / "DEVELOPMENT_STATUS.md"
    changelog_path = project_root / "CHANGELOG.md"
    
    # Проверка на файловете
    if not pyproject_path.exists():
        print(f"Error: {pyproject_path} not found", file=sys.stderr)
        sys.exit(1)
    
    # Извличане на версията
    version = get_version_from_pyproject(pyproject_path)
    if not version:
        print("Error: Could not read version from pyproject.toml", file=sys.stderr)
        sys.exit(1)
    
    # Извличане на датата
    date = get_git_commit_date()
    
    print(f"📦 Canonical version: {version}")
    print(f"📅 Last commit date: {date}")
    print()
    
    # Синхронизация
    updated = False
    
    if readme_path.exists():
        print(f"Updating README.md...")
        if update_readme_version(readme_path, version):
            print(f"  ✅ README.md updated")
            updated = True
        else:
            print(f"  ❌ Failed to update README.md", file=sys.stderr)
    
    if dev_status_path.exists():
        print(f"Updating DEVELOPMENT_STATUS.md...")
        if update_development_status(dev_status_path, version, date):
            print(f"  ✅ DEVELOPMENT_STATUS.md updated (version: {version}, date: {date})")
            updated = True
        else:
            print(f"  ❌ Failed to update DEVELOPMENT_STATUS.md", file=sys.stderr)
    
    if changelog_path.exists():
        print(f"Checking CHANGELOG.md...")
        update_changelog_version(changelog_path, version)
    
    if updated:
        print()
        print("✅ Version synchronization completed!")
        print(f"All files now use version: {version}")
    else:
        print()
        print("⚠️  No files were updated")

if __name__ == "__main__":
    main()

