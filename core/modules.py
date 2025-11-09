"""ЖАР 1.8 - Професионална модулна система
Управление на импорти, пакети и зависимости.
"""

import os
from dataclasses import dataclass, field
from typing import Any

from .bytecode import Code
from .compiler import compile_to_vm
from .convert import convert_to_vm_tuple
from .exceptions import (
    ZharFileError,
    ZharRuntimeError,
)
from .syntax.parser import parse


@dataclass
class ModuleInfo:
    """Информация за модул."""

    name: str
    path: str
    version: str = "1.0.0"
    description: str = ""
    author: str = ""
    dependencies: list[str] = field(default_factory=list)
    exports: list[str] = field(default_factory=list)
    is_stdlib: bool = False
    is_cached: bool = False

    def __post_init__(self):
        pass


class ModuleLoader:
    """Система за зареждане на модули."""

    def __init__(self):
        self.loaded_modules: dict[str, dict[str, Any]] = {}
        self.module_cache: dict[str, Code] = {}
        self.search_paths: list[str] = []
        self.stdlib_path: str | None = None
        self.current_module: str | None = None
        self._loading_stack: set[str] = set()  # Защита от циклични импорти

        # Автоматично намери stdlib
        self._find_stdlib()

        # Добави текущата директория
        self.add_search_path(os.getcwd())

    def _find_stdlib(self):
        """Намира стандартната библиотека."""
        # Опит да намерим std/ директорията
        possible_paths = [
            os.path.join(os.path.dirname(__file__), "..", "std"),
            os.path.join(os.getcwd(), "std"),
            "/usr/local/lib/zhar/std",
            os.path.expanduser("~/.zhar/std"),
        ]

        for path in possible_paths:
            abs_path = os.path.abspath(path)
            if os.path.exists(abs_path) and os.path.isdir(abs_path):
                self.stdlib_path = abs_path
                break

        if self.stdlib_path:
            self.add_search_path(self.stdlib_path)

    def add_search_path(self, path: str):
        """Добавя път за търсене на модули."""
        abs_path = os.path.abspath(path)
        if abs_path not in self.search_paths:
            self.search_paths.append(abs_path)

    def find_module(self, name: str) -> str | None:
        """Намира файла на модул по име."""
        # Конвертирай име.подмодул -> име/подмодул.zhar
        path_parts = name.split(".")

        for search_path in self.search_paths:
            # Опция 1: име.zhar
            if len(path_parts) == 1:
                module_file = os.path.join(search_path, f"{name}.zhar")
                if os.path.exists(module_file):
                    return module_file

            # Опция 2: име/подмодул.zhar
            module_dir = os.path.join(search_path, *path_parts[:-1])
            module_file = os.path.join(module_dir, f"{path_parts[-1]}.zhar")
            if os.path.exists(module_file):
                return module_file

            # Опция 3: име/__init__.zhar (пакет)
            if len(path_parts) == 1:
                init_file = os.path.join(search_path, name, "__init__.zhar")
                if os.path.exists(init_file):
                    return init_file

        return None

    def load_module_info(self, module_path: str) -> ModuleInfo:
        """Зарежда информация за модул от коментарите в началото."""
        info = ModuleInfo(
            name=os.path.basename(module_path).replace(".zhar", ""), path=module_path
        )

        try:
            with open(module_path, encoding="utf-8") as f:
                lines = f.readlines()

            # Търси метаданни в коментари в първите 20 реда
            for _i, line in enumerate(lines[:20]):
                line = line.strip()
                if line.startswith("# @"):
                    # Парсира метаданни като # @version: 1.2.0
                    if ":" in line:
                        key, value = line[2:].split(":", 1)
                        key = key.strip()
                        value = value.strip()

                        if key == "version":
                            info.version = value
                        elif key == "description":
                            info.description = value
                        elif key == "author":
                            info.author = value
                        elif key == "depends":
                            info.dependencies = [
                                dep.strip() for dep in value.split(",")
                            ]
                        elif key == "exports":
                            info.exports = [exp.strip() for exp in value.split(",")]

            # Проверка дали е stdlib
            if self.stdlib_path and module_path.startswith(self.stdlib_path):
                info.is_stdlib = True

        except Exception as _:
            # Ако има грешка при четене, използва default стойности
            pass

        return info

    def compile_module(self, module_path: str) -> Code:
        """Компилира модул до bytecode."""
        if module_path in self.module_cache:
            return self.module_cache[module_path]

        try:
            with open(module_path, encoding="utf-8") as f:
                source = f.read()

            # Парсира и компилира
            ast = parse(source)
            tuple_ast = convert_to_vm_tuple(ast)
            bytecode = compile_to_vm(tuple_ast)

            # Добави метаданни към bytecode
            if hasattr(bytecode, 'filename'):
                bytecode.filename = module_path
            elif hasattr(bytecode, 'metadata'):
                if not hasattr(bytecode, 'metadata'):
                    bytecode.metadata = {}
                bytecode.metadata['filename'] = module_path
            # Store source lines as metadata if the Code class supports it
            if hasattr(bytecode, 'metadata'):
                if not hasattr(bytecode, 'metadata'):
                    bytecode.metadata = {}
                bytecode.metadata['source_lines'] = source.splitlines()

            # Кешира
            self.module_cache[module_path] = bytecode
            return bytecode

        except Exception as e:
            raise ZharFileError(
                f"Грешка при компилиране на модул '{module_path}': {e}",
                path=module_path,
                operation="compile",
            )

    def import_module(self, name: str, vm=None) -> dict[str, Any]:
        """Импортира модул и връща неговите експорти."""
        # Проверка за циклични импорти
        if name in self._loading_stack:
            raise ZharRuntimeError(f"Цикличен импорт на модул '{name}'")

        # Ако вече е зареден, върни кешираната версия
        if name in self.loaded_modules:
            return self.loaded_modules[name]

        # Намери модула
        module_path = self.find_module(name)
        if not module_path:
            # Опит за стандартен модул
            stdlib_suggestions = []
            if self.stdlib_path:
                try:
                    stdlib_modules = [
                        f.replace(".zhar", "")
                        for f in os.listdir(self.stdlib_path)
                        if f.endswith(".zhar")
                    ]
                    # Намери сходни имена
                    stdlib_suggestions = [
                        m for m in stdlib_modules if name.lower() in m.lower()
                    ]
                except Exception:
                    pass

            error = ZharFileError(
                f"Модулът '{name}' не е намерен", path=name, operation="import"
            )
            if stdlib_suggestions:
                error.add_hint(f"Възможни модули: {', '.join(stdlib_suggestions[:3])}")
            error.add_hint("Проверете правописа на името на модула")
            error.add_hint("Уверете се, че модулът съществува в search path-а")
            raise error

        # Зареди информация за модула
        info = self.load_module_info(module_path)

        # Проверка на зависимости
        self._loading_stack.add(name)
        try:
            for dep in info.dependencies:
                if dep not in self.loaded_modules:
                    self.import_module(dep, vm)
        finally:
            self._loading_stack.remove(name)

        # Компилира модула
        bytecode = self.compile_module(module_path)

        # Изпълнява модула
        if vm is None:
            from .vm import VM

            vm = VM()

        old_current = self.current_module
        self.current_module = name

        try:
            module_namespace = vm.run_module(bytecode)
        finally:
            self.current_module = old_current

        # Ако модулът дефинира __exports__, използвай само тях
        if "__exports__" in module_namespace:
            exports = module_namespace["__exports__"]
            if isinstance(exports, list):
                filtered_namespace = {
                    key: module_namespace[key]
                    for key in exports
                    if key in module_namespace
                }
            else:
                filtered_namespace = module_namespace
        else:
            # Иначе експортирай всички публични (не започват с _)
            filtered_namespace = {
                key: value
                for key, value in module_namespace.items()
                if not key.startswith("_")
            }

        # Добави метаданни
        filtered_namespace["__module_info__"] = info

        # Кешира
        self.loaded_modules[name] = filtered_namespace
        return filtered_namespace

    def reload_module(self, name: str, vm=None) -> dict[str, Any]:
        """Презарежда модул (за разработка)."""
        # Изчисти кеша
        if name in self.loaded_modules:
            del self.loaded_modules[name]

        # Изчисти bytecode кеша
        module_path = self.find_module(name)
        if module_path and module_path in self.module_cache:
            del self.module_cache[module_path]

        # Зареди отново
        return self.import_module(name, vm)

    def list_available_modules(self) -> list[ModuleInfo]:
        """Показва всички налични модули."""
        modules = []

        for search_path in self.search_paths:
            if not os.path.exists(search_path):
                continue

            try:
                for item in os.listdir(search_path):
                    item_path = os.path.join(search_path, item)

                    # .zhar файлове
                    if item.endswith(".zhar"):
                        info = self.load_module_info(item_path)
                        modules.append(info)

                    # Пакети (директории с __init__.zhar)
                    elif os.path.isdir(item_path):
                        init_file = os.path.join(item_path, "__init__.zhar")
                        if os.path.exists(init_file):
                            info = self.load_module_info(init_file)
                            info.name = item
                            modules.append(info)
            except Exception:
                continue

        return modules

    def get_module_info(self, name: str) -> ModuleInfo | None:
        """Връща информация за модул без да го зарежда."""
        module_path = self.find_module(name)
        if module_path:
            return self.load_module_info(module_path)
        return None


# Глобален module loader
module_loader = ModuleLoader()


# Convenience функции за използване във VM
def импортирай(module_name: str, vm=None) -> dict[str, Any]:
    """Основната функция за импортиране на модули."""
    return module_loader.import_module(module_name, vm)


def презареди(module_name: str, vm=None) -> dict[str, Any]:
    """Презарежда модул (за debug)."""
    return module_loader.reload_module(module_name, vm)


def модули() -> list[ModuleInfo]:
    """Показва всички налични модули."""
    return module_loader.list_available_modules()


def инфо_модул(module_name: str) -> ModuleInfo | None:
    """Показва информация за модул."""
    return module_loader.get_module_info(module_name)
