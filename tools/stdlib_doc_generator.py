#!/usr/bin/env python3
"""
Скрипт за автоматично генериране на BG/EN документация на stdlib.

Генерира документация от .zhar файлове в std/ директорията:
- Извлича функция дефиниции и коментари
- Генерира BG и EN документация
- Създава HTML/Markdown файлове за публикуване

Авторизация: VI Team Security Group
Версия: 1.0.0
"""

import re
import os
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class FunctionDoc:
    """Документация за функция."""
    name: str
    params: List[str]
    description_bg: str = ""
    description_en: str = ""
    examples: List[str] = field(default_factory=list)
    return_type: Optional[str] = None
    line: int = 0
    col: int = 0


@dataclass
class ModuleDoc:
    """Документация за модул."""
    name: str
    path: str
    version: str = "1.0.0"
    description_bg: str = ""
    description_en: str = ""
    author: str = ""
    functions: List[FunctionDoc] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    exports: List[str] = field(default_factory=list)


class StdlibDocGenerator:
    """Генератор на документация за stdlib."""

    def __init__(self, root_path: str = "."):
        self.root = Path(root_path).resolve()
        self.std_path = self.root / "std"
        self.docs_path = self.root / "docs" / "stdlib"
        self.docs_bg_path = self.docs_path / "bg"
        self.docs_en_path = self.docs_path / "en"
        self.modules: List[ModuleDoc] = []

    def parse_zhar_file(self, file_path: Path) -> Optional[ModuleDoc]:
        """Парсира .zhar файл и извлича документация."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                lines = content.split("\n")
        except Exception as e:
            print(f"⚠️  Грешка при четене на {file_path}: {e}")
            return None

        # Извличаме метаданни от коментари в началото
        # Конвертираме file_path към абсолютен път ако е относителен
        abs_file_path = file_path if file_path.is_absolute() else self.root / file_path
        try:
            relative_path = abs_file_path.relative_to(self.root)
        except ValueError:
            # Ако не може да се извлече относителен път, използваме пълния път
            relative_path = Path(file_path)
        
        module = ModuleDoc(
            name=abs_file_path.stem,
            path=str(relative_path)
        )

        # Парсиране на метаданни (# @version, # @author, # @description)
        for i, line in enumerate(lines[:20]):
            line = line.strip()
            if line.startswith("# @"):
                if ":" in line:
                    key, value = line[2:].split(":", 1)
                    key = key.strip()
                    value = value.strip()
                    if key == "version":
                        module.version = value
                    elif key == "author":
                        module.author = value
                    elif key == "description":
                        module.description_bg = value
                        # За сега EN е същото като BG, но може да се добави транслация
                        module.description_en = value

        # Парсиране на секции (# ═══════════════════════════════════)
        # Извличаме описанието от първите коментари преди функциите
        for i, line in enumerate(lines[:30]):
            line_stripped = line.strip()
            if line_stripped.startswith("#") and not line_stripped.startswith("# @"):
                comment = line_stripped[1:].strip()
                # Пропускаме метаданни и разделители
                if not comment.startswith("@") and not comment.startswith("═") and comment:
                    if not module.description_bg:
                        module.description_bg = comment
                    elif len(module.description_bg) < 200:  # Ограничаваме дължината
                        module.description_bg += " " + comment
                # Ако срещнем разделител, спираме
                if "═" in comment:
                    break

        # Използваме реалния парсер за извличане на функции
        try:
            import sys
            sys.path.insert(0, str(self.root))
            from core.syntax.parser import parse
            from core.syntax.ast import Function, Parameter
            
            ast = parse(content)
            
            # Извличаме функции от AST
            if ast and hasattr(ast, 'body') and ast.body:
                for stmt in ast.body:
                    # Проверяваме дали е Function statement
                    if isinstance(stmt, Function):
                        # Извличаме параметри с типови анотации
                        params = []
                        if hasattr(stmt, 'params') and stmt.params:
                            for param in stmt.params:
                                if isinstance(param, Parameter):
                                    param_name = param.name
                                    # Добавяме типова анотация, ако има такава
                                    if hasattr(param, 'type_annotation') and param.type_annotation:
                                        param_type = self._extract_type_annotation(param.type_annotation)
                                        if param_type:
                                            param_name = f"{param_name}: {param_type}"
                                    params.append(param_name)
                                elif hasattr(param, 'name'):
                                    params.append(param.name)
                                elif isinstance(param, str):
                                    params.append(param)
                        
                        # Извличаме коментари преди функцията и в началото на тялото от source
                        description_bg = ""
                        description_en = ""
                        examples = []
                        return_type_str = ""
                        
                        # Извличаме return type от AST
                        if hasattr(stmt, 'return_type') and stmt.return_type:
                            return_type_str = self._extract_type_annotation(stmt.return_type)
                        
                        # Търсим коментари преди функцията и в началото на тялото
                        func_line = getattr(stmt, 'line', 0)
                        if func_line > 0:
                            # func_line е 1-based, но lines е 0-based
                            line_idx = func_line - 1
                            if 0 <= line_idx < len(lines):
                                comment_lines_list = []
                                
                                # Първо търсим коментари ПРЕДИ функцията (до 2 реда назад)
                                for j in range(line_idx - 1, max(-1, line_idx - 3), -1):
                                    if 0 <= j < len(lines):
                                        line = lines[j].strip()
                                        # Пропускаме празни редове
                                        if not line:
                                            if comment_lines_list:
                                                break
                                            continue
                                        # Ако не е коментар, спираме
                                        if not line.startswith("#"):
                                            break
                                        comment = line[1:].strip()
                                        # Пропускаме метаданни, разделители и секционни заглавия
                                        if (comment and 
                                            not comment.startswith("@") and 
                                            not comment.startswith("═") and
                                            not comment.startswith("══════") and
                                            len(comment) > 0 and
                                            not comment.isspace()):
                                            is_section_header = (
                                                (comment.isupper() and len(comment) > 15)
                                                or "══════" in comment
                                                or comment.startswith("═")
                                            )
                                            if not is_section_header:
                                                comment_lines_list.insert(0, comment)
                                
                                # След това търсим коментари В НАЧАЛОТО на тялото на функцията (до 3 реда напред)
                                # Функцията започва на line_idx, тялото започва след {
                                body_start = line_idx
                                # Търсим отварящата скоба {
                                for j in range(line_idx, min(len(lines), line_idx + 5)):
                                    if 0 <= j < len(lines):
                                        line = lines[j]
                                        if "{" in line:
                                            body_start = j + 1
                                            break
                                
                                # Търсим коментари в началото на тялото
                                body_comments = []
                                for j in range(body_start, min(len(lines), body_start + 3)):
                                    if 0 <= j < len(lines):
                                        line = lines[j].strip()
                                        # Ако не е коментар или празен ред, спираме
                                        if not line:
                                            continue
                                        if not line.startswith("#"):
                                            break
                                        comment = line[1:].strip()
                                        # Пропускаме метаданни и разделители
                                        if (comment and 
                                            not comment.startswith("@") and 
                                            not comment.startswith("═") and
                                            len(comment) > 0 and
                                            not comment.isspace()):
                                            body_comments.append(comment)
                                
                                # Комбинираме коментарите от преди функцията и от тялото
                                all_comments = comment_lines_list + body_comments
                                
                                # Съединяваме коментарите
                                if all_comments:
                                    # Взимаме коментарите, които са най-релевантни за функцията
                                    if len(all_comments) == 1:
                                        description_bg = all_comments[0]
                                    elif len(all_comments) == 2:
                                        # Ако имаме два коментара, съединяваме ги
                                        description_bg = ". ".join(all_comments)
                                    else:
                                        # Ако имаме повече коментари, взимаме първите два от тялото
                                        # (те са по-релевантни) или всички ако са малко
                                        if body_comments:
                                            description_bg = ". ".join(body_comments[:2])
                                        else:
                                            description_bg = ". ".join(all_comments[:2])
                                    
                                    # Ограничаваме дължината на описанието
                                    if len(description_bg) > 200:
                                        description_bg = description_bg[:200] + "..."
                                    
                                    # Извличаме примери от коментарите
                                    examples = self._extract_examples_from_comments(all_comments)
                        
                        func_doc = FunctionDoc(
                            name=stmt.name,
                            params=params,
                            description_bg=description_bg.strip(),
                            description_en=description_en.strip(),
                            examples=examples,
                            return_type=return_type_str,
                            line=func_line,
                            col=getattr(stmt, 'col', 0)
                        )
                        module.functions.append(func_doc)
                
                # Ако имаме функции, не използваме regex fallback
                if module.functions:
                    pass  # Успешно извлечени функции
                else:
                    # AST е празен или няма функции, използваме regex fallback
                    print(f"⚠️  Няма функции в AST за {abs_file_path.name}, използвам regex fallback")
                    self._parse_functions_regex(module, lines)
            else:
                # AST е празен или не е парсиран правилно, използваме regex fallback
                print(f"⚠️  AST е празен за {abs_file_path.name}, използвам regex fallback")
                self._parse_functions_regex(module, lines)
        except Exception as e:
            # Fallback на regex парсиране ако AST парсирането не работи
            print(f"⚠️  Грешка при AST парсиране на {abs_file_path.name}: {e}, използвам regex fallback")
            # Не показваме пълния traceback, за да не претрупваме изхода
            import traceback
            if "ParseError" in str(type(e).__name__):
                # При ParseError просто използваме regex fallback
                self._parse_functions_regex(module, lines)
            else:
                # При други грешки показваме traceback за дебъг
                traceback.print_exc()
                self._parse_functions_regex(module, lines)

        # Извличаме exports (модул.Име = Име)
        for line in lines:
            if "модул." in line and "=" in line:
                # Парсираме модул.Име = Име
                match = re.search(r"модул\.(\w+)\s*=\s*(\w+)", line)
                if match:
                    export_name = match.group(1)
                    if export_name not in module.exports:
                        module.exports.append(export_name)

        return module

    def _parse_functions_regex(self, module: ModuleDoc, lines: List[str]):
        """Fallback метод за парсиране на функции с regex."""
        # Парсиране на функции с regex (fallback)
        function_pattern = r"функция\s+(\w+)\s*\((.*?)\)\s*{"
        
        for i, line in enumerate(lines):
            # Проверяваме за функция дефиниция
            match = re.search(function_pattern, line)
            if match:
                func_name = match.group(1)
                params_str = match.group(2).strip()
                params = [p.strip() for p in params_str.split(",")] if params_str else []
                
                # Извличаме коментари преди функцията
                description_bg = ""
                description_en = ""
                examples = []
                
                # Търсим коментари преди функцията (до 5 реда назад)
                for j in range(max(0, i - 5), i):
                    comment_line = lines[j].strip()
                    if comment_line.startswith("#"):
                        comment = comment_line[1:].strip()
                        # Пропускаме метаданни и разделители
                        if (comment and 
                            not comment.startswith("@") and 
                            not comment.startswith("═") and
                            not comment.startswith("══════")):
                            if description_bg:
                                description_bg += " " + comment
                            else:
                                description_bg = comment
                
                func_doc = FunctionDoc(
                    name=func_name,
                    params=params,
                    description_bg=description_bg.strip(),
                    description_en=description_en.strip(),
                    examples=examples,
                    line=i + 1,
                    col=0
                )
                module.functions.append(func_doc)

    def scan_stdlib(self) -> List[ModuleDoc]:
        """Сканира std/ директорията за .zhar файлове."""
        modules = []
        
        if not self.std_path.exists():
            print(f"❌ std/ директорията не съществува: {self.std_path}")
            return modules

        # Сканираме всички .zhar файлове и групираме по име
        modules_by_name: Dict[str, Tuple[ModuleDoc, Path]] = {}  # name -> (module, file_path)
        
        for zhar_file in sorted(self.std_path.rglob("*.zhar")):
            # Пропускаме backup файлове
            if ".backup" in zhar_file.name or ".autofix" in zhar_file.name:
                continue
            
            print(f"📄 Парсиране на {zhar_file.relative_to(self.root)}...")
            module = self.parse_zhar_file(zhar_file)
            if module:
                module_name = module.name
                # Ако вече имаме модул с това име, сравняваме по брой функции
                # Запазваме модула с повече функции (по-пълен)
                if module_name in modules_by_name:
                    existing_module, existing_path = modules_by_name[module_name]
                    if len(module.functions) > len(existing_module.functions):
                        # Заменяме стария модул с новия (има повече функции)
                        modules_by_name[module_name] = (module, zhar_file)
                        print(f"  ✅ Заменен модул {module_name} с по-пълен вариант ({len(module.functions)} функции от {zhar_file.relative_to(self.root)})")
                    else:
                        # Старият модул е по-пълен, пропускаме новия
                        print(f"  ⏭️  Пропускаме модул {module_name} (има по-пълен вариант с {len(existing_module.functions)} функции от {existing_path.relative_to(self.root)})")
                else:
                    # Нов модул, добавяме го
                    modules_by_name[module_name] = (module, zhar_file)
        
        # Конвертираме dict в list
        modules = [module for module, _ in modules_by_name.values()]
        return modules
    
    def _extract_type_annotation(self, type_annotation) -> str:
        """Извлича типова анотация като низ."""
        if not type_annotation:
            return ""
        
        try:
            # Ако е TypeAnnotation node, извличаме името
            if hasattr(type_annotation, 'type_name'):
                type_name = type_annotation.type_name
                # Ако има generic аргументи, добавяме ги
                if hasattr(type_annotation, 'generic_args') and type_annotation.generic_args:
                    args = [self._extract_type_annotation(arg) for arg in type_annotation.generic_args]
                    return f"{type_name}<{', '.join(args)}>"
                # Ако е речник, добавяме key и value типове
                if hasattr(type_annotation, 'is_dict') and type_annotation.is_dict:
                    if hasattr(type_annotation, 'key_type') and hasattr(type_annotation, 'value_type'):
                        key_type = self._extract_type_annotation(type_annotation.key_type)
                        value_type = self._extract_type_annotation(type_annotation.value_type)
                        return f"речник<{key_type}, {value_type}>"
                return type_name
            # Ако е низ, връщаме го директно
            if isinstance(type_annotation, str):
                return type_annotation
            # Ако има name attribute, използваме го
            if hasattr(type_annotation, 'name'):
                return type_annotation.name
            # Ако има __str__ метод, използваме го
            return str(type_annotation)
        except Exception as e:
            # При грешка, връщаме празен низ
            return ""
    
    def _extract_examples_from_comments(self, comments: List[str]) -> List[str]:
        """Извлича примери от коментари."""
        examples = []
        in_example = False
        current_example = []
        
        for comment in comments:
            comment_lower = comment.lower().strip()
            # Проверяваме дали коментарът започва с маркер за пример
            example_markers = ["пример:", "примери:", "example:", "examples:", "usage:", "употреба:"]
            has_marker = any(comment_lower.startswith(marker) for marker in example_markers)
            
            if has_marker:
                # Започваме нов пример
                if current_example:
                    examples.append(" ".join(current_example))
                # Премахваме маркера и добавяме коментара
                for marker in example_markers:
                    if comment_lower.startswith(marker):
                        example_text = comment[len(marker):].strip()
                        if example_text:
                            current_example = [example_text]
                        else:
                            current_example = []
                        break
                in_example = True
            elif in_example:
                # Ако сме в пример, добавяме коментара
                if comment.strip():
                    current_example.append(comment)
                # Ако коментарът е много дълъг или не прилича на код, спираме
                if len(current_example) > 5:
                    examples.append(" ".join(current_example[:5]))
                    current_example = []
                    in_example = False
        
        # Добавяме последния пример, ако има такъв
        if current_example:
            examples.append(" ".join(current_example))
        
        # Филтрираме примерите - премахваме тези, които са твърде кратки или не приличат на код
        filtered_examples = []
        for example in examples[:3]:
            example_trimmed = example.strip()
            # Пропускаме примери, които са твърде кратки или не приличат на код
            if len(example_trimmed) > 10 and any(marker in example_trimmed for marker in ["(", "=", "функция", "нека", "let", "function"]):
                filtered_examples.append(example_trimmed)
        
        return filtered_examples

    def generate_module_doc_bg(self, module: ModuleDoc) -> str:
        """Генерира BG документация за модул."""
        doc = f"# {module.name}\n\n"
        
        if module.description_bg:
            doc += f"{module.description_bg}\n\n"
        
        doc += f"**Версия:** {module.version}\n"
        if module.author:
            doc += f"**Автор:** {module.author}\n"
        doc += f"**Път:** `{module.path}`\n\n"
        
        if module.dependencies:
            doc += f"**Зависимости:** {', '.join(module.dependencies)}\n\n"
        
        if module.exports:
            doc += f"**Експорти:** {', '.join(module.exports)}\n\n"
        
        doc += "---\n\n"
        
        if module.functions:
            doc += "## Функции\n\n"
            for func in module.functions:
                # Форматираме сигнатурата с return type, ако има такъв
                params_str = ', '.join(func.params)
                signature = f"### `{func.name}({params_str})`"
                if func.return_type:
                    signature += f" -> `{func.return_type}`"
                doc += f"{signature}\n\n"
                
                if func.description_bg:
                    doc += f"{func.description_bg}\n\n"
                
                # Добавяме примери, ако има такива
                if func.examples:
                    doc += "**Примери:**\n\n"
                    for example in func.examples:
                        doc += f"```zhar\n{example}\n```\n\n"
                
                doc += "---\n\n"
        
        return doc

    def generate_module_doc_en(self, module: ModuleDoc) -> str:
        """Генерира EN документация за модул."""
        doc = f"# {module.name}\n\n"
        
        if module.description_en:
            doc += f"{module.description_en}\n\n"
        elif module.description_bg:
            doc += f"{module.description_bg}\n\n"  # Fallback to BG
        
        doc += f"**Version:** {module.version}\n"
        if module.author:
            doc += f"**Author:** {module.author}\n"
        doc += f"**Path:** `{module.path}`\n\n"
        
        if module.dependencies:
            doc += f"**Dependencies:** {', '.join(module.dependencies)}\n\n"
        
        if module.exports:
            doc += f"**Exports:** {', '.join(module.exports)}\n\n"
        
        doc += "---\n\n"
        
        if module.functions:
            doc += "## Functions\n\n"
            for func in module.functions:
                doc += f"### `{func.name}({', '.join(func.params)})`\n\n"
                if func.description_en:
                    doc += f"{func.description_en}\n\n"
                elif func.description_bg:
                    doc += f"{func.description_bg}\n\n"  # Fallback to BG
                if func.return_type:
                    doc += f"**Returns:** `{func.return_type}`\n\n"
                if func.examples:
                    doc += "**Examples:**\n\n"
                    for example in func.examples:
                        doc += f"```zhar\n{example}\n```\n\n"
                doc += "---\n\n"
        
        return doc

    def generate_index_bg(self, modules: List[ModuleDoc]) -> str:
        """Генерира BG индекс страница."""
        doc = "# Стандартна библиотека на ЖАР\n\n"
        doc += f"Автоматично генерирана документация на {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        doc += "## Модули\n\n"
        
        # Групираме по категории
        categories: Dict[str, List[ModuleDoc]] = {}
        for module in modules:
            # Извличаме категория от пътя (напр. std/math/алгебра.zhar -> math)
            parts = Path(module.path).parts
            if len(parts) >= 2:
                category = parts[1]  # std/math -> math
            else:
                category = "other"
            
            if category not in categories:
                categories[category] = []
            categories[category].append(module)
        
        # Генерираме таблица по категории
        for category, category_modules in sorted(categories.items()):
            doc += f"### {category.capitalize()}\n\n"
            doc += "| Модул | Описание | Функции | Версия |\n"
            doc += "|-------|----------|---------|--------|\n"
            
            for module in sorted(category_modules, key=lambda m: m.name):
                func_count = len(module.functions)
                description = module.description_bg[:50] + "..." if len(module.description_bg) > 50 else module.description_bg
                doc += f"| [{module.name}]({module.name}.md) | {description} | {func_count} | {module.version} |\n"
            
            doc += "\n"
        
        return doc

    def generate_index_en(self, modules: List[ModuleDoc]) -> str:
        """Генерира EN индекс страница."""
        doc = "# ЖАР Standard Library\n\n"
        doc += f"Auto-generated documentation on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        doc += "## Modules\n\n"
        
        # Групираме по категории
        categories: Dict[str, List[ModuleDoc]] = {}
        for module in modules:
            # Извличаме категория от пътя
            parts = Path(module.path).parts
            if len(parts) >= 2:
                category = parts[1]
            else:
                category = "other"
            
            if category not in categories:
                categories[category] = []
            categories[category].append(module)
        
        # Генерираме таблица по категории
        for category, category_modules in sorted(categories.items()):
            doc += f"### {category.capitalize()}\n\n"
            doc += "| Module | Description | Functions | Version |\n"
            doc += "|--------|-------------|-----------|--------|\n"
            
            for module in sorted(category_modules, key=lambda m: m.name):
                func_count = len(module.functions)
                description = module.description_en[:50] + "..." if len(module.description_en) > 50 else (module.description_bg[:50] + "..." if len(module.description_bg) > 50 else module.description_bg)
                doc += f"| [{module.name}]({module.name}.md) | {description} | {func_count} | {module.version} |\n"
            
            doc += "\n"
        
        return doc

    def generate_docs(self):
        """Генерира BG/EN документация за всички модули."""
        print("🔍 Сканиране на stdlib...")
        modules = self.scan_stdlib()
        self.modules = modules
        
        if not modules:
            print("❌ Не са намерени модули в std/")
            return
        
        print(f"✅ Намерени {len(modules)} модула")
        
        # Създаваме директории
        self.docs_bg_path.mkdir(parents=True, exist_ok=True)
        self.docs_en_path.mkdir(parents=True, exist_ok=True)
        
        # Генерираме документация за всеки модул
        for module in modules:
            print(f"📝 Генериране на документация за {module.name}...")
            
            # BG документация
            bg_doc = self.generate_module_doc_bg(module)
            bg_file = self.docs_bg_path / f"{module.name}.md"
            with open(bg_file, "w", encoding="utf-8") as f:
                f.write(bg_doc)
            
            # EN документация
            en_doc = self.generate_module_doc_en(module)
            en_file = self.docs_en_path / f"{module.name}.md"
            with open(en_file, "w", encoding="utf-8") as f:
                f.write(en_doc)
        
        # Генерираме индекс страници
        print("📑 Генериране на индекс страници...")
        bg_index = self.generate_index_bg(modules)
        with open(self.docs_bg_path / "index.md", "w", encoding="utf-8") as f:
            f.write(bg_index)
        
        en_index = self.generate_index_en(modules)
        with open(self.docs_en_path / "index.md", "w", encoding="utf-8") as f:
            f.write(en_index)
        
        print(f"✅ Документация генерирана в {self.docs_path}")
        print(f"   BG: {self.docs_bg_path}")
        print(f"   EN: {self.docs_en_path}")

    def generate_json_metadata(self):
        """Генерира JSON metadata за всички модули."""
        metadata = {
            "version": "1.0.0",
            "generated_at": datetime.now().isoformat(),
            "modules": []
        }
        
        for module in self.modules:
            module_data = {
                "name": module.name,
                "path": module.path,
                "version": module.version,
                "description_bg": module.description_bg,
                "description_en": module.description_en,
                "author": module.author,
                "dependencies": module.dependencies,
                "exports": module.exports,
                "functions": [
                    {
                        "name": func.name,
                        "params": func.params,
                        "description_bg": func.description_bg,
                        "description_en": func.description_en,
                        "return_type": func.return_type,
                        "line": func.line,
                        "col": func.col
                    }
                    for func in module.functions
                ]
            }
            metadata["modules"].append(module_data)
        
        metadata_file = self.docs_path / "metadata.json"
        with open(metadata_file, "w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Metadata генериран в {metadata_file}")


def main():
    """Главна функция."""
    import argparse
    
    parser = argparse.ArgumentParser(description="ЖАР Stdlib Documentation Generator")
    parser.add_argument("--root", default=".", help="Root path of the project")
    parser.add_argument("--json", action="store_true", help="Generate JSON metadata")
    parser.add_argument("--bg-only", action="store_true", help="Generate only BG documentation")
    parser.add_argument("--en-only", action="store_true", help="Generate only EN documentation")
    
    args = parser.parse_args()
    
    generator = StdlibDocGenerator(root_path=args.root)
    generator.generate_docs()
    
    if args.json:
        generator.generate_json_metadata()


if __name__ == "__main__":
    main()

