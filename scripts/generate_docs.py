#!/usr/bin/env python3
"""
Вграден doc генератор за ЖАР стандартна библиотека

Автоматично извлича документация от коментари и генерира HTML.
Поддържа локализация (BG/EN) от langpacks.
"""

import re
import json
import os
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime

# Цветове за терминал
GREEN = "\033[32m"
YELLOW = "\033[33m"
RESET = "\033[0m"
BOLD = "\033[1m"

@dataclass
class DocItem:
    """Един елемент от документацията"""
    name: str
    doc_type: str  # "function", "type", "module", "constant"
    description: str
    examples: List[str] = field(default_factory=list)
    params: List[Dict[str, str]] = field(default_factory=list)
    returns: Optional[str] = None
    stability: Optional[str] = None
    file_path: str = ""
    line_number: int = 0

@dataclass
class ModuleDoc:
    """Документация за модул"""
    name: str
    description: str
    items: List[DocItem] = field(default_factory=list)
    submodules: List[str] = field(default_factory=list)

class DocGenerator:
    """Генератор на документация"""
    
    def __init__(self, project_root: Path, lang: str = "bg"):
        self.project_root = project_root
        self.lang = lang
        self.langpack = self._load_langpack()
        self.modules: Dict[str, ModuleDoc] = {}
        
    def _load_langpack(self) -> Dict:
        """Зарежда langpack за локализация"""
        langpack_path = self.project_root / "langpacks" / f"{self.lang}.json"
        if langpack_path.exists():
            with open(langpack_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}
    
    def _translate(self, key: str, default: str = None) -> str:
        """Превежда ключ от langpack"""
        if default is None:
            default = key
        return self.langpack.get(key, default)
    
    def extract_rust_docs(self, file_path: Path) -> List[DocItem]:
        """Извлича документация от Rust файл"""
        items = []
        
        if not file_path.exists():
            return items
        
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            lines = content.split("\n")
        
        current_doc = []
        current_item: Optional[DocItem] = None
        in_doc_comment = False
        
        for i, line in enumerate(lines, 1):
            # Проверка за doc коментар
            if line.strip().startswith("///"):
                in_doc_comment = True
                doc_line = line.strip()[3:].strip()
                current_doc.append(doc_line)
            elif line.strip().startswith("//!"):
                # Module-level коментар
                in_doc_comment = True
                doc_line = line.strip()[3:].strip()
                current_doc.append(doc_line)
            else:
                if in_doc_comment and current_doc:
                    # Завършваме текущия doc коментар
                    if current_item:
                        current_item.description = "\n".join(current_doc)
                    current_doc = []
                    in_doc_comment = False
                
                # Търсене за функции, типове, константи
                # Функция: pub fn име(...)
                fn_match = re.search(r'pub\s+fn\s+(\w+)', line)
                if fn_match:
                    item = DocItem(
                        name=fn_match.group(1),
                        doc_type="function",
                        description="",
                        file_path=str(file_path.relative_to(self.project_root)),
                        line_number=i
                    )
                    items.append(item)
                    current_item = item
                    if current_doc:
                        item.description = "\n".join(current_doc)
                        current_doc = []
                
                # Тип: pub struct име / pub enum име
                struct_match = re.search(r'pub\s+(struct|enum)\s+(\w+)', line)
                if struct_match:
                    item = DocItem(
                        name=struct_match.group(2),
                        doc_type="type",
                        description="",
                        file_path=str(file_path.relative_to(self.project_root)),
                        line_number=i
                    )
                    items.append(item)
                    current_item = item
                    if current_doc:
                        item.description = "\n".join(current_doc)
                        current_doc = []
                
                # Константа: pub const име
                const_match = re.search(r'pub\s+const\s+(\w+)', line)
                if const_match:
                    item = DocItem(
                        name=const_match.group(1),
                        doc_type="constant",
                        description="",
                        file_path=str(file_path.relative_to(self.project_root)),
                        line_number=i
                    )
                    items.append(item)
                    current_item = item
                    if current_doc:
                        item.description = "\n".join(current_doc)
                        current_doc = []
        
        return items
    
    def extract_zhar_docs(self, file_path: Path) -> List[DocItem]:
        """Извлича документация от ЖАР файл"""
        items = []
        
        if not file_path.exists():
            return items
        
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            lines = content.split("\n")
        
        current_doc = []
        current_item: Optional[DocItem] = None
        
        for i, line in enumerate(lines, 1):
            # Проверка за doc коментар
            if line.strip().startswith("///"):
                doc_line = line.strip()[3:].strip()
                current_doc.append(doc_line)
            else:
                if current_doc and current_item:
                    current_item.description = "\n".join(current_doc)
                    current_doc = []
                
                # Търсене за функции
                # Функция: функция име(...)
                fn_match = re.search(r'функция\s+(\w+)', line)
                if fn_match:
                    item = DocItem(
                        name=fn_match.group(1),
                        doc_type="function",
                        description="",
                        file_path=str(file_path.relative_to(self.project_root)),
                        line_number=i
                    )
                    items.append(item)
                    current_item = item
                    if current_doc:
                        item.description = "\n".join(current_doc)
                        current_doc = []
        
        return items
    
    def scan_module(self, module_path: Path) -> ModuleDoc:
        """Сканира модул и извлича документация"""
        module_name = module_path.stem
        
        # Четене на lib.rs за описание на модула
        lib_rs = module_path / "lib.rs"
        description = ""
        if lib_rs.exists():
            with open(lib_rs, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip().startswith("//!"):
                        description += line.strip()[3:].strip() + "\n"
        
        module_doc = ModuleDoc(
            name=module_name,
            description=description.strip()
        )
        
        # Сканиране на .rs файлове
        for rs_file in module_path.glob("*.rs"):
            if rs_file.name == "lib.rs":
                continue
            items = self.extract_rust_docs(rs_file)
            module_doc.items.extend(items)
        
        # Сканиране на .zhar файлове
        for zhar_file in module_path.glob("*.zhar"):
            items = self.extract_zhar_docs(zhar_file)
            module_doc.items.extend(items)
        
        return module_doc
    
    def scan_stdlib(self):
        """Сканира цялата стандартна библиотека"""
        std_path = self.project_root / "std"
        
        if not std_path.exists():
            print(f"{YELLOW}⚠️  std директорията не съществува{RESET}")
            return
        
        # Сканиране на модули
        for module_dir in std_path.iterdir():
            if module_dir.is_dir() and (module_dir / "lib.rs").exists():
                print(f"Сканирам модул: {module_dir.name}")
                module_doc = self.scan_module(module_dir)
                self.modules[module_dir.name] = module_doc
    
    def generate_html(self, output_path: Path):
        """Генерира HTML документация"""
        html = f"""<!DOCTYPE html>
<html lang="{self.lang}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{self._translate("stdlib_docs_title", "ЖАР Standard Library Documentation")}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
            border-left: 4px solid #3498db;
            padding-left: 15px;
        }}
        h3 {{
            color: #555;
            margin-top: 20px;
        }}
        .module {{
            background: white;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .item {{
            margin: 15px 0;
            padding: 15px;
            background: #f9f9f9;
            border-left: 3px solid #3498db;
            border-radius: 4px;
        }}
        .item-name {{
            font-weight: bold;
            color: #2980b9;
            font-size: 1.1em;
        }}
        .item-type {{
            display: inline-block;
            background: #3498db;
            color: white;
            padding: 2px 8px;
            border-radius: 3px;
            font-size: 0.85em;
            margin-left: 10px;
        }}
        .item-description {{
            margin-top: 10px;
            color: #666;
        }}
        .item-meta {{
            margin-top: 10px;
            font-size: 0.9em;
            color: #888;
        }}
        code {{
            background: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: "Courier New", monospace;
        }}
        pre {{
            background: #2c3e50;
            color: #ecf0f1;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: #888;
            border-top: 1px solid #ddd;
        }}
    </style>
</head>
<body>
    <h1>{self._translate("stdlib_docs_title", "ЖАР Standard Library Documentation")}</h1>
    <p><em>{self._translate("generated_on", "Генерирано на")} {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</em></p>
    
"""
        
        # Генериране на съдържание по модули
        for module_name, module_doc in sorted(self.modules.items()):
            html += f"""
    <div class="module">
        <h2>{module_name}</h2>
        {f'<p>{module_doc.description}</p>' if module_doc.description else ''}
"""
            
            # Групиране по тип
            functions = [item for item in module_doc.items if item.doc_type == "function"]
            types = [item for item in module_doc.items if item.doc_type == "type"]
            constants = [item for item in module_doc.items if item.doc_type == "constant"]
            
            if functions:
                html += f"        <h3>{self._translate('functions', 'Функции')}</h3>\n"
                for item in functions:
                    html += self._generate_item_html(item)
            
            if types:
                html += f"        <h3>{self._translate('types', 'Типове')}</h3>\n"
                for item in types:
                    html += self._generate_item_html(item)
            
            if constants:
                html += f"        <h3>{self._translate('constants', 'Константи')}</h3>\n"
                for item in constants:
                    html += self._generate_item_html(item)
            
            html += "    </div>\n"
        
        html += f"""
    <div class="footer">
        <p>{self._translate("docs_footer", "ЖАР Standard Library - Автоматично генерирана документация")}</p>
    </div>
</body>
</html>
"""
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)
        
        print(f"{GREEN}✅ HTML документацията е генерирана: {output_path}{RESET}")
    
    def _generate_item_html(self, item: DocItem) -> str:
        """Генерира HTML за един елемент"""
        type_labels = {
            "function": self._translate("function", "Функция"),
            "type": self._translate("type", "Тип"),
            "constant": self._translate("constant", "Константа")
        }
        
        html = f"""
        <div class="item">
            <div class="item-name">
                {item.name}
                <span class="item-type">{type_labels.get(item.doc_type, item.doc_type)}</span>
            </div>
"""
        
        if item.description:
            html += f'            <div class="item-description">{item.description}</div>\n'
        
        if item.file_path:
            html += f'            <div class="item-meta">📄 {item.file_path}:{item.line_number}</div>\n'
        
        html += "        </div>\n"
        
        return html

def main():
    """Главна функция"""
    import sys
    
    project_root = Path(__file__).parent.parent
    lang = sys.argv[1] if len(sys.argv) > 1 else "bg"
    output_dir = project_root / "docs" / "html"
    output_file = output_dir / "stdlib.html"
    
    print(f"{BOLD}Генериране на документация...{RESET}")
    print(f"Език: {lang}")
    print(f"Изход: {output_file}")
    
    generator = DocGenerator(project_root, lang)
    generator.scan_stdlib()
    generator.generate_html(output_file)
    
    print(f"{GREEN}✅ Готово!{RESET}")

if __name__ == "__main__":
    main()

