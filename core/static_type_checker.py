"""
Силна статична типизация по подразбиране за ЖАР.

Типовете се знаят при компилация → компилаторът може да:
- inline-ва функции
- разгръща шаблони (generic) без runtime overhead
- премахва проверки, които Python прави постоянно
"""

from typing import Any, Dict, List, Optional, Set, Tuple
from dataclasses import dataclass, field

from .bytecode import Code, Instruction
from .typecheck_v3 import typecheck_v3, TypecheckError
from .syntax.ast import Program


@dataclass
class TypeInfo:
    """Информация за тип на израз или променлива."""
    type_name: str
    is_generic: bool = False
    generic_params: List[str] = field(default_factory=list)
    is_inlineable: bool = False  # Може ли функцията да се inline-ва
    is_const: bool = False  # Дали е константа (compile-time известна)


@dataclass
class InlineCandidate:
    """Кандидат за inline-ване."""
    function_name: str
    function_code: Code
    call_site: int  # Позиция на извикването
    arg_types: List[str]  # Типове на аргументите
    can_inline: bool = True


class StaticTypeChecker:
    """Статичен тип проверяващ с оптимизации."""
    
    def __init__(self, strict: bool = True):
        """
        Инициализира статичен тип проверяващ.
        
        Args:
            strict: Строг режим (по подразбиране True - типизацията е задължителна)
        """
        self.strict = strict
        self.type_env: Dict[str, TypeInfo] = {}
        self.function_types: Dict[str, Tuple[List[str], str]] = {}  # name -> (params, return)
        self.inline_candidates: List[InlineCandidate] = []
        self.generic_instances: Dict[str, Dict[str, str]] = {}  # generic_name -> {param: concrete_type}
        self.errors: List[TypecheckError] = []
    
    def check_program(self, prog: Program) -> List[TypecheckError]:
        """
        Проверява програмата за типови грешки.
        
        Args:
            prog: AST програма
            
        Returns:
            Списък от типови грешки (празен ако няма грешки)
        """
        # Извикай съществуващата типова проверка
        self.errors = typecheck_v3(prog, strict_mode=self.strict)
        
        # Ако има грешки и сме в strict режим, спри
        if self.errors and self.strict:
            return self.errors
        
        # Събери типова информация за оптимизации
        self._collect_type_info(prog)
        
        return self.errors
    
    def _collect_type_info(self, prog: Program) -> None:
        """Събира типова информация от програмата."""
        # TODO: Имплементирай събиране на типова информация
        # Това ще се използва за оптимизации
        pass
    
    def can_inline_function(self, func_name: str, arg_types: List[str]) -> bool:
        """
        Проверява дали функция може да се inline-ва.
        
        Args:
            func_name: Име на функцията
            arg_types: Типове на аргументите
            
        Returns:
            True ако функцията може да се inline-ва
        """
        # Малки функции (до 10 инструкции) могат да се inline-ват
        if func_name in self.function_types:
            # TODO: Проверка за размер на функцията
            return True
        
        # Функции с известни типове могат да се inline-ват
        if func_name in self.type_env:
            type_info = self.type_env[func_name]
            return type_info.is_inlineable
        
        return False
    
    def expand_generic(self, generic_name: str, type_params: Dict[str, str]) -> Optional[str]:
        """
        Разгръща generic тип без runtime overhead.
        
        Args:
            generic_name: Име на generic типа (напр. "Списък")
            type_params: Параметри на generic типа (напр. {"T": "число"})
            
        Returns:
            Конкретен тип или None ако не може да се разгръща
        """
        # Проверка дали вече имаме инстанция
        key = f"{generic_name}<{','.join(f'{k}={v}' for k, v in type_params.items())}>"
        if key in self.generic_instances:
            return key
        
        # Създай нова инстанция
        self.generic_instances[generic_name] = type_params
        return key


class InlineOptimizer:
    """Оптимизатор за inline-ване на функции."""
    
    def __init__(self, type_checker: StaticTypeChecker):
        """
        Инициализира inline оптимизатор.
        
        Args:
            type_checker: Статичен тип проверяващ
        """
        self.type_checker = type_checker
        self.inlined_functions: Set[str] = set()
    
    def optimize(self, code: Code, function_map: Dict[str, Code]) -> Code:
        """
        Оптимизира код чрез inline-ване на функции.
        
        Args:
            code: Код за оптимизация
            function_map: Речник с функции (name -> Code)
            
        Returns:
            Оптимизиран код
        """
        optimized_instrs = []
        i = 0
        
        while i < len(code.instrs):
            instr = code.instrs[i]
            
            # Търси CALL инструкции
            if instr.op == "CALL" and instr.arg is not None:
                nargs = int(instr.arg)
                
                # Проверка дали имаме LOAD_NAME преди CALL
                if i >= nargs + 1:
                    # Проверка за функция
                    func_load_idx = i - nargs - 1
                    if func_load_idx >= 0 and code.instrs[func_load_idx].op == "LOAD_NAME":
                        func_name_idx = code.instrs[func_load_idx].arg
                        if func_name_idx is not None:
                            func_name = code.names[func_name_idx]
                            
                            # Проверка дали може да се inline-ва
                            if func_name in function_map:
                                func_code = function_map[func_name]
                                
                                # Малки функции (до 10 инструкции) inline-ваме
                                if len(func_code.instrs) <= 10:
                                    # Inline-вай функцията
                                    optimized_instrs.extend(self._inline_function(
                                        func_code, nargs, code
                                    ))
                                    i += nargs + 2  # Пропусни CALL и аргументите
                                    self.inlined_functions.add(func_name)
                                    continue
            
            optimized_instrs.append(instr)
            i += 1
        
        return Code(
            consts=code.consts,
            names=code.names,
            instrs=optimized_instrs,
            argnames=code.argnames,
            name=code.name,
        )
    
    def _inline_function(self, func_code: Code, nargs: int, caller_code: Code) -> List[Instruction]:
        """
        Inline-ва функция в мястото на извикването.
        
        Args:
            func_code: Код на функцията
            nargs: Брой аргументи
            caller_code: Код на извикващия
            
        Returns:
            Списък от инструкции за заместване на CALL
        """
        # За сега просто връщаме инструкциите на функцията
        # TODO: Правилно обработване на аргументи и локални променливи
        return func_code.instrs.copy()


class GenericExpander:
    """Разгръщане на generics при компилация."""
    
    def __init__(self, type_checker: StaticTypeChecker):
        """
        Инициализира generic expander.
        
        Args:
            type_checker: Статичен тип проверяващ
        """
        self.type_checker = type_checker
        self.expanded_types: Dict[str, str] = {}
    
    def expand_generic_type(self, generic_name: str, type_params: Dict[str, str]) -> str:
        """
        Разгръща generic тип при компилация.
        
        Args:
            generic_name: Име на generic типа
            type_params: Параметри
            
        Returns:
            Конкретен тип
        """
        # Проверка дали вече е разгърнат
        key = f"{generic_name}<{','.join(f'{k}={v}' for k, v in sorted(type_params.items()))}>"
        if key in self.expanded_types:
            return self.expanded_types[key]
        
        # Разгърни типа
        expanded = self.type_checker.expand_generic(generic_name, type_params)
        if expanded:
            self.expanded_types[key] = expanded
            return expanded
        
        return key


class RuntimeCheckRemover:
    """Премахва runtime проверки, които могат да се направят при компилация."""
    
    def __init__(self, type_checker: StaticTypeChecker):
        """
        Инициализира runtime check remover.
        
        Args:
            type_checker: Статичен тип проверяващ
        """
        self.type_checker = type_checker
    
    def optimize(self, code: Code) -> Code:
        """
        Премахва ненужни runtime проверки.
        
        Args:
            code: Код за оптимизация
            
        Returns:
            Оптимизиран код
        """
        optimized_instrs = []
        i = 0
        
        while i < len(code.instrs):
            instr = code.instrs[i]
            
            # Премахни типови проверки за известни типове
            if instr.op == "TYPE_CHECK":
                # Ако типът е известен при компилация, премахни проверката
                # TODO: Имплементирай проверка за известни типове
                pass
            
            # Премахни проверки за None за известни non-nullable типове
            if instr.op == "CHECK_NONE":
                # TODO: Имплементирай проверка за nullable типове
                pass
            
            optimized_instrs.append(instr)
            i += 1
        
        return Code(
            consts=code.consts,
            names=code.names,
            instrs=optimized_instrs,
            argnames=code.argnames,
            name=code.name,
        )


def compile_with_static_types(
    prog: Program,
    strict: bool = True,
    inline_functions: bool = True,
    expand_generics: bool = True,
    remove_runtime_checks: bool = True,
) -> Tuple[Code, List[TypecheckError]]:
    """
    Компилира програма със статична типизация и оптимизации.
    
    Args:
        prog: AST програма
        strict: Строг режим (типизацията е задължителна)
        inline_functions: Inline-вай функции
        expand_generics: Разгръщай generics
        remove_runtime_checks: Премахвай runtime проверки
        
    Returns:
        Tuple от (компилиран код, списък от грешки)
    """
    # Статична типова проверка (задължителна)
    type_checker = StaticTypeChecker(strict=strict)
    errors = type_checker.check_program(prog)
    
    # Ако има грешки и сме в strict режим, спри
    if errors and strict:
        return Code([], [], [], None, "<error>"), errors
    
    # Компилирай до байткод
    from .compiler_bc import compile_program
    code = compile_program(prog)
    
    # Приложи оптимизации
    if inline_functions:
        inline_optimizer = InlineOptimizer(type_checker)
        # TODO: Подай function_map
        # code = inline_optimizer.optimize(code, function_map)
        pass
    
    if remove_runtime_checks:
        check_remover = RuntimeCheckRemover(type_checker)
        code = check_remover.optimize(code)
    
    return code, errors

