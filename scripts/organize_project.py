#!/usr/bin/env python3
"""Скрипт за организация на файловете в проекта ЖАР.
==================================================

Този скрипт:
1. Премества backup файлове в .backups/ директория
2. Организира документацията
3. Почиства временни файлове
4. Организира examples директорията
5. Създава логична структура
"""

import os
import shutil
from pathlib import Path
from collections import defaultdict
import json

# Цветове за output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    """Печата header."""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.RESET}\n")


def print_success(text):
    """Печата success."""
    print(f"{Colors.GREEN}✅ {text}{Colors.RESET}")


def print_error(text):
    """Печата error."""
    print(f"{Colors.RED}❌ {text}{Colors.RESET}")


def print_info(text):
    """Печата info."""
    print(f"{Colors.BLUE}ℹ️  {text}{Colors.RESET}")


def print_warning(text):
    """Печата warning."""
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.RESET}")


class ProjectOrganizer:
    """Организатор на проекта."""
    
    def __init__(self, root_dir):
        self.root = Path(root_dir)
        self.stats = defaultdict(int)
        self.moved_files = []
        self.errors = []
        
    def organize_backup_files(self):
        """Премества backup файлове в .backups/."""
        print_header("📦 Организиране на Backup Файлове")
        
        backup_dir = self.root / ".backups"
        backup_dir.mkdir(exist_ok=True)
        
        # Намиране на всички backup файлове (но не тези в .backups/)
        backup_patterns = ["*.backup", "*.autofix_backup"]
        backup_files = []
        
        for pattern in backup_patterns:
            for file_path in self.root.rglob(pattern):
                if file_path.is_file():
                    # Пропускаме файлове, които вече са в .backups/
                    try:
                        file_path.relative_to(backup_dir)
                        # Файлът е в backup_dir, пропускаме го
                        continue
                    except ValueError:
                        # Файлът не е в backup_dir, добавяме го
                        backup_files.append(file_path)
        
        print_info(f"Намерени {len(backup_files)} backup файла")
        
        # Групиране по директория
        by_dir = defaultdict(list)
        for file_path in backup_files:
            rel_path = file_path.relative_to(self.root)
            parent = rel_path.parent
            by_dir[parent].append(file_path)
        
        # Преместване
        for parent_dir, files in by_dir.items():
            target_dir = backup_dir / parent_dir
            target_dir.mkdir(parents=True, exist_ok=True)
            
            for file_path in files:
                try:
                    target = target_dir / file_path.name
                    if target.exists():
                        # Добавяне на timestamp ако файлът съществува
                        import time
                        timestamp = int(time.time())
                        target = target_dir / f"{file_path.stem}_{timestamp}{file_path.suffix}"
                    
                    shutil.move(str(file_path), str(target))
                    self.moved_files.append((str(file_path), str(target)))
                    self.stats['backups'] += 1
                    print_success(f"Преместен: {file_path.relative_to(self.root)}")
                except Exception as e:
                    self.errors.append(f"Грешка при {file_path}: {e}")
                    print_error(f"Грешка при {file_path}: {e}")
    
    def organize_documentation(self):
        """Организира документацията."""
        print_header("📚 Организиране на Документацията")
        
        docs_dir = self.root / "docs"
        docs_dir.mkdir(exist_ok=True)
        
        # Създаване на поддиректории
        subdirs = {
            "reports": docs_dir / "reports",
            "status": docs_dir / "status",
            "guides": docs_dir / "guides",
        }
        
        for name, path in subdirs.items():
            path.mkdir(exist_ok=True)
        
        # Файлове за преместване
        report_files = [
            "CODE_ANALYSIS_REPORT.md",
            "ERRORS_FOUND.md",
            "ERRORS_FIXED.md",
            "WARNINGS_SUMMARY.md",
            "WARNINGS_FIXED.md",
            "TEST_IMPROVEMENTS_SUMMARY.md",
        ]
        
        status_files = [
            "CI_COMPLETE_SUMMARY.md",
            "CI_SETUP_COMPLETE.md",
            "CI_SETUP_FINAL.md",
            "MIGRATION_PHASE1_COMPLETE.md",
            "MIGRATION_IMPROVEMENTS.md",
            "EXAMPLES_MIGRATION_PROGRESS.md",
            "EXAMPLES_TEST_REPORT.md",
            "GOLDEN_TESTS_COMPLETE.md",
            "RUST_CORE_STABILITY_REPORT.md",
            "RUST_ANALYZER_FIX.md",
            "DEPLOYMENT.md",
            "DOCKER_SETUP_COMPLETE.md",
            "LEGAL_DOCS_COMPLETE.md",
            "PUBLIC_PLAYGROUND_AND_HERO_PROJECTS_COMPLETE.md",
            "RELEASE_SETUP_COMPLETE.md",
            "RELEASE_SYSTEM_COMPLETE.md",
            "TEAM_FEEDBACK_ACTION_PLAN.md",
        ]
        
        guide_files = [
            "QUICKSTART.md",
            "CONTRIBUTING.md",
            "CODING_STANDARD_README.md",
            "VSCODE_SETUP.md",
        ]
        
        # Преместване на файлове
        for filename in report_files:
            file_path = self.root / filename
            if file_path.exists():
                target = subdirs["reports"] / filename
                try:
                    if target.exists():
                        print_warning(f"{filename} вече съществува в reports/")
                    else:
                        shutil.move(str(file_path), str(target))
                        self.moved_files.append((str(file_path), str(target)))
                        self.stats['docs_reports'] += 1
                        print_success(f"Преместен: {filename} → docs/reports/")
                except Exception as e:
                    self.errors.append(f"Грешка при {filename}: {e}")
                    print_error(f"Грешка при {filename}: {e}")
        
        for filename in status_files:
            file_path = self.root / filename
            if file_path.exists():
                target = subdirs["status"] / filename
                try:
                    if target.exists():
                        print_warning(f"{filename} вече съществува в status/")
                    else:
                        shutil.move(str(file_path), str(target))
                        self.moved_files.append((str(file_path), str(target)))
                        self.stats['docs_status'] += 1
                        print_success(f"Преместен: {filename} → docs/status/")
                except Exception as e:
                    self.errors.append(f"Грешка при {filename}: {e}")
                    print_error(f"Грешка при {filename}: {e}")
        
        for filename in guide_files:
            file_path = self.root / filename
            if file_path.exists():
                target = subdirs["guides"] / filename
                try:
                    if target.exists():
                        print_warning(f"{filename} вече съществува в guides/")
                    else:
                        shutil.move(str(file_path), str(target))
                        self.moved_files.append((str(file_path), str(target)))
                        self.stats['docs_guides'] += 1
                        print_success(f"Преместен: {filename} → docs/guides/")
                except Exception as e:
                    self.errors.append(f"Грешка при {filename}: {e}")
                    print_error(f"Грешка при {filename}: {e}")
    
    def organize_examples(self):
        """Организира examples директорията."""
        print_header("📝 Организиране на Examples")
        
        examples_dir = self.root / "examples"
        if not examples_dir.exists():
            print_warning("examples/ директорията не съществува")
            return
        
        # Преместване на разпръснати .zhar файлове в подходящи директории
        root_zhar_files = [
            "aot_example.zhar",
            "async_parallel_example.zhar",
            "parallel_compute.zhar",
            "parallel_example.zhar",
            "performance_test.zhar",
            "type_system_examples.zhar",
            "vm_optimization_example.zhar",
            "игра_змия.zhar",
            "математика.zhar",
            "уеб_приложение.zhar",
            "mvp_0.1_basic.zhar",
        ]
        
        advanced_dir = examples_dir / "advanced"
        advanced_dir.mkdir(exist_ok=True)
        
        for filename in root_zhar_files:
            file_path = examples_dir / filename
            if file_path.exists():
                target = advanced_dir / filename
                try:
                    if target.exists():
                        print_warning(f"{filename} вече съществува в advanced/")
                    else:
                        shutil.move(str(file_path), str(target))
                        self.moved_files.append((str(file_path), str(target)))
                        self.stats['examples'] += 1
                        print_success(f"Преместен: {filename} → examples/advanced/")
                except Exception as e:
                    self.errors.append(f"Грешка при {filename}: {e}")
                    print_error(f"Грешка при {filename}: {e}")
        
        # Преместване на .py и .rs файлове
        root_py_files = [
            "execution_modes_example.py",
            "execution_modes_vm_example.py",
            "ownership_example.py",
        ]
        
        for filename in root_py_files:
            file_path = examples_dir / filename
            if file_path.exists():
                target = examples_dir / "advanced" / filename
                try:
                    if target.exists():
                        print_warning(f"{filename} вече съществува")
                    else:
                        shutil.move(str(file_path), str(target))
                        self.moved_files.append((str(file_path), str(target)))
                        self.stats['examples'] += 1
                        print_success(f"Преместен: {filename} → examples/advanced/")
                except Exception as e:
                    self.errors.append(f"Грешка при {filename}: {e}")
        
        # Преместване на .rs файлове
        rs_files = list(examples_dir.glob("*.rs"))
        for file_path in rs_files:
            target = examples_dir / "advanced" / file_path.name
            try:
                if target.exists():
                    print_warning(f"{file_path.name} вече съществува")
                else:
                    shutil.move(str(file_path), str(target))
                    self.moved_files.append((str(file_path), str(target)))
                    self.stats['examples'] += 1
                    print_success(f"Преместен: {file_path.name} → examples/advanced/")
            except Exception as e:
                self.errors.append(f"Грешка при {file_path}: {e}")
    
    def organize_root_files(self):
        """Организира файловете в root директорията."""
        print_header("📁 Организиране на Root Файлове")
        
        # Преместване на .md файлове, които не са основни
        md_files_to_move = {
            "BULGARIAN_INTEGRATION_PLAN.md": "docs/guides/",
            "IMPLEMENTATION_SUMMARY.md": "docs/reports/",
            "ORGANIZATION_SUMMARY.md": "docs/reports/",
            "PROJECT_STRUCTURE.md": "docs/guides/",
            "RELEASE_NOTES.md": "docs/",
            "RELEASE.md": "docs/",
            "CHANGELOG.md": "docs/",  # Може да остане в root, но по-добре в docs
        }
        
        for filename, target_dir in md_files_to_move.items():
            file_path = self.root / filename
            if file_path.exists():
                target = self.root / target_dir / filename
                target.parent.mkdir(parents=True, exist_ok=True)
                try:
                    if target.exists():
                        print_warning(f"{filename} вече съществува в {target_dir}")
                    else:
                        shutil.move(str(file_path), str(target))
                        self.moved_files.append((str(file_path), str(target)))
                        self.stats['root_files'] += 1
                        print_success(f"Преместен: {filename} → {target_dir}")
                except Exception as e:
                    self.errors.append(f"Грешка при {filename}: {e}")
                    print_error(f"Грешка при {filename}: {e}")
    
    def create_organization_log(self):
        """Създава лог на организацията."""
        log_file = self.root / ".organization_log.json"
        
        log_data = {
            "stats": dict(self.stats),
            "moved_files": self.moved_files,
            "errors": self.errors,
        }
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2, ensure_ascii=False)
        
        print_success(f"Лог създаден: {log_file}")
    
    def run(self):
        """Изпълнява цялата организация."""
        print_header("🗂️  Организация на Проекта ЖАР")
        
        print_info("Започва организация на файловете...")
        
        # Изпълняване на стъпките
        self.organize_backup_files()
        self.organize_documentation()
        self.organize_examples()
        self.organize_root_files()
        
        # Създаване на лог
        self.create_organization_log()
        
        # Показване на статистики
        print_header("📊 Статистики")
        print_info(f"Преместени backup файлове: {self.stats['backups']}")
        print_info(f"Преместени документи (reports): {self.stats['docs_reports']}")
        print_info(f"Преместени документи (status): {self.stats['docs_status']}")
        print_info(f"Преместени документи (guides): {self.stats['docs_guides']}")
        print_info(f"Преместени examples: {self.stats['examples']}")
        print_info(f"Преместени root файлове: {self.stats['root_files']}")
        print_info(f"Общо преместени файлове: {sum(self.stats.values())}")
        print_info(f"Грешки: {len(self.errors)}")
        
        if self.errors:
            print_header("⚠️  Грешки")
            for error in self.errors:
                print_error(error)
        
        print_header("✅ Организацията завърши!")
        print_success("Всички файлове са организирани успешно!")


def main():
    """Главна функция."""
    import sys
    
    root_dir = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    
    organizer = ProjectOrganizer(root_dir)
    organizer.run()


if __name__ == "__main__":
    main()

