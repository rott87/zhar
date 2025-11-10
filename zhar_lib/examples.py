"""
Библиотека с примери за ЖАР

Предоставя лесен достъп до всички примерни програми и демонстрации.
"""

from pathlib import Path
from typing import Dict, List, Optional


class ExamplesLibrary:
    """Библиотека с примери за ЖАР"""

    def __init__(self, base_path: Optional[Path] = None):
        """Инициализира библиотеката с примери"""
        if base_path is None:
            # Намираме root директорията на проекта
            current = Path(__file__).parent
            while not (current / "core").exists() and current.parent != current:
                current = current.parent
            base_path = current
        self.base_path = Path(base_path)
        self.examples_path = self.base_path / "examples"
        self._cache: Dict[str, List[str]] = {}

    def list_examples(self, category: Optional[str] = None) -> List[str]:
        """Връща списък с всички примери или примери от дадена категория"""
        if category:
            category_path = self.examples_path / category
            if not category_path.exists():
                return []
            return [
                str(f.relative_to(self.examples_path))
                for f in category_path.glob("*.zhar")
                if f.is_file()
            ]
        else:
            examples = []
            for f in self.examples_path.rglob("*.zhar"):
                if f.is_file() and "backup" not in f.name and "autofix" not in f.name:
                    examples.append(str(f.relative_to(self.examples_path)))
            return sorted(examples)

    def get_example(self, path: str) -> Optional[str]:
        """Връща съдържанието на примерен файл"""
        full_path = self.examples_path / path
        if not full_path.exists() or not full_path.is_file():
            return None
        try:
            return full_path.read_text(encoding="utf-8")
        except (OSError, IOError, UnicodeDecodeError):
            return None

    def get_categories(self) -> List[str]:
        """Връща списък с категориите примери"""
        categories = []
        if not self.examples_path.exists():
            return categories
        for item in self.examples_path.iterdir():
            if item.is_dir() and not item.name.startswith("__"):
                categories.append(item.name)
        return sorted(categories)

    def search_examples(self, query: str) -> List[str]:
        """Търси примери по ключова дума"""
        results = []
        query_lower = query.lower()
        for example_path in self.list_examples():
            example_name = Path(example_path).stem.lower()
            if query_lower in example_name:
                results.append(example_path)
            else:
                # Търси в съдържанието
                content = self.get_example(example_path)
                if content and query_lower in content.lower():
                    results.append(example_path)
        return results

    def get_example_info(self, path: str) -> Dict:
        """Връща информация за пример"""
        full_path = self.examples_path / path
        if not full_path.exists():
            return {}
        stat = full_path.stat()
        content = self.get_example(path)
        return {
            "path": path,
            "name": full_path.stem,
            "size": stat.st_size,
            "lines": len(content.splitlines()) if content else 0,
            "category": str(Path(path).parent),
            "exists": True,
        }

    def run_example(self, path: str) -> Dict:
        """Изпълнява пример и връща резултата"""
        from core.parser import Parser
        from core.lexer import lex
        from core.convert import convert_to_vm_tuple
        from core.compiler import compile_to_vm
        from core.vm import VM

        content = self.get_example(path)
        if not content:
            return {"success": False, "error": "Примерът не е намерен"}

        try:
            # Parse
            tokens = lex(content)
            parser = Parser(tokens)
            ast = parser.parse()

            # Compile
            tuple_ast = convert_to_vm_tuple(ast)
            bytecode = compile_to_vm(tuple_ast)

            # Execute
            vm = VM()
            result = vm.run(bytecode)

            return {
                "success": True,
                "result": result,
                "path": path,
            }
        except (SyntaxError, NameError, TypeError, ValueError, RuntimeError) as e:
            return {
                "success": False,
                "error": str(e),
                "path": path,
            }

