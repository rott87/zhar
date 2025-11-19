"""
Bytecode компилатор за IR v3
=============================

Компилира IR v3 структури към VM bytecode.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from .zir_v3 import (
    ProgramIR, FunctionIR, BasicBlockIR, IRInstruction,
    IROpcode, IROperand, IRTypeKind
)
from .bytecode import Code, Instruction


class BytecodeCompilerV3:
    """Компилатор за конвертиране на IR v3 към bytecode."""
    
    def __init__(self, program: ProgramIR):
        """Инициализира bytecode компилатор.
        
        Args:
            program: ProgramIR за компилация
        """
        self.program = program
        self.function_index: Dict[str, int] = {}
        self.code_objects: List[Code] = []
    
    def build_function_table(self) -> None:
        """Изгражда таблица с индекси на функциите."""
        self.function_index = {}
        for idx, func_name in enumerate(self.program.functions.keys()):
            self.function_index[func_name] = idx
    
    def compile_all(self) -> Code:
        """Компилира цялата програма.
        
        Returns:
            Code обект за главната функция (entrypoint)
        """
        # Изгради таблица с функции
        self.build_function_table()
        
        # Компилирай всички функции
        for func_name, func in self.program.functions.items():
            code_obj = self.compile_function(func)
            self.code_objects.append(code_obj)
        
        # Върни код обекта за entrypoint
        if self.program.entrypoint and self.program.entrypoint in self.program.functions:
            entry_idx = self.function_index[self.program.entrypoint]
            return self.code_objects[entry_idx]
        
        # Fallback: върни първия код обект
        if self.code_objects:
            return self.code_objects[0]
        
        # Празна програма
        return Code([], [], [], name="<empty>")
    
    def compile_function(self, func: FunctionIR) -> Code:
        """Компилира функция към bytecode.
        
        Args:
            func: FunctionIR за компилация
            
        Returns:
            Code обект
        """
        constants: List[Any] = []
        names: List[str] = []
        instructions: List[Instruction] = []
        
        # Изгради таблица с локални променливи
        local_names = [local.name for local in func.locals]
        # Добави параметрите в names (за достъп)
        param_names = [param.name for param in func.params]
        all_names = param_names + local_names
        
        # Компилирай блоковете (засега линейно, по-късно по CFG)
        if func.entry_block:
            for block in func.blocks:
                for instr in block.instructions:
                    compiled = self.compile_instruction(instr, constants, names, all_names)
                    if compiled:
                        instructions.extend(compiled)
        
        # Добави RETURN в края (ако няма)
        if not instructions or instructions[-1].op != "RETURN":
            instructions.append(Instruction("RETURN", None))
        
        return Code(
            consts=constants,
            names=names,
            instrs=instructions,
            argnames=param_names,
            name=func.name
        )
    
    def compile_instruction(self, instr: IRInstruction, 
                           constants: List[Any], 
                           names: List[str],
                           local_names: List[str]) -> List[Instruction]:
        """Компилира IR инструкция към bytecode.
        
        Args:
            instr: IRInstruction за компилация
            constants: Списък с константи (ще се модифицира)
            names: Списък с имена (ще се модифицира)
            local_names: Списък с локални имена
            
        Returns:
            Списък от bytecode инструкции
        """
        result: List[Instruction] = []
        
        if instr.opcode == IROpcode.LOAD_CONST:
            # LOAD_CONST: зарежда константа
            if instr.args:
                const_op = instr.args[0]
                if const_op.kind == "const":
                    # Добави константата в списъка
                    const_idx = self._add_const(constants, const_op.value)
                    result.append(Instruction("LOAD_CONST", const_idx))
        
        elif instr.opcode == IROpcode.LOAD_GLOBAL:
            # LOAD_GLOBAL: зарежда глобална променлива
            if instr.args:
                global_op = instr.args[0]
                if global_op.kind == "global":
                    name = global_op.value
                    name_idx = self._add_name(names, name)
                    result.append(Instruction("LOAD_NAME", name_idx))
        
        elif instr.opcode == IROpcode.LOAD_LOCAL:
            # LOAD_LOCAL: зарежда локална променлива
            if instr.args:
                local_op = instr.args[0]
                if local_op.kind == "local":
                    local_idx = local_op.value
                    if local_idx < len(local_names):
                        name = local_names[local_idx]
                        name_idx = self._add_name(names, name)
                        result.append(Instruction("LOAD_NAME", name_idx))
        
        elif instr.opcode == IROpcode.STORE_GLOBAL:
            # STORE_GLOBAL: запазва глобална променлива
            if instr.args:
                global_op = instr.args[0]
                if global_op.kind == "global":
                    name = global_op.value
                    name_idx = self._add_name(names, name)
                    result.append(Instruction("STORE_NAME", name_idx))
        
        elif instr.opcode == IROpcode.STORE_LOCAL:
            # STORE_LOCAL: запазва локална променлива
            if instr.args:
                local_op = instr.args[0]
                if local_op.kind == "local":
                    local_idx = local_op.value
                    if local_idx < len(local_names):
                        name = local_names[local_idx]
                        name_idx = self._add_name(names, name)
                        result.append(Instruction("STORE_NAME", name_idx))
        
        elif instr.opcode == IROpcode.CALL:
            # CALL: извикване на функция
            if instr.args:
                func_op = instr.args[0]
                arg_ops = instr.args[1:] if len(instr.args) > 1 else []
                
                # Компилирай аргументите (в обратен ред за стека)
                for arg_op in reversed(arg_ops):
                    if arg_op.kind == "const":
                        const_idx = self._add_const(constants, arg_op.value)
                        result.append(Instruction("LOAD_CONST", const_idx))
                    elif arg_op.kind == "local":
                        local_idx = arg_op.value
                        if local_idx < len(local_names):
                            name = local_names[local_idx]
                            name_idx = self._add_name(names, name)
                            result.append(Instruction("LOAD_NAME", name_idx))
                    elif arg_op.kind == "temp":
                        # Временни променливи се игнорират (вече са на стека)
                        pass
                
                # Извикване на функцията
                if func_op.kind == "func":
                    func_name = func_op.value
                    if func_name in self.function_index:
                        # Локална функция - директно CALL
                        # Засега използваме CALL с име
                        name_idx = self._add_name(names, func_name)
                        result.append(Instruction("LOAD_NAME", name_idx))
                        result.append(Instruction("CALL", len(arg_ops)))
                    else:
                        # Built-in или глобална функция
                        name_idx = self._add_name(names, func_name)
                        result.append(Instruction("LOAD_NAME", name_idx))
                        result.append(Instruction("CALL", len(arg_ops)))
                else:
                    # Функцията е на стека (от израз)
                    result.append(Instruction("CALL", len(arg_ops)))
        
        elif instr.opcode == IROpcode.RETURN:
            # RETURN: връщане от функция
            if instr.args:
                # Връща стойност
                return_op = instr.args[0]
                if return_op.kind == "const":
                    const_idx = self._add_const(constants, return_op.value)
                    result.append(Instruction("LOAD_CONST", const_idx))
                elif return_op.kind == "local":
                    local_idx = return_op.value
                    if local_idx < len(local_names):
                        name = local_names[local_idx]
                        name_idx = self._add_name(names, name)
                        result.append(Instruction("LOAD_NAME", name_idx))
            result.append(Instruction("RETURN", None))
        
        elif instr.opcode == IROpcode.PRINT:
            # PRINT: built-in печат
            if instr.args:
                # Компилирай аргументите
                for arg_op in reversed(instr.args):
                    if arg_op.kind == "const":
                        const_idx = self._add_const(constants, arg_op.value)
                        result.append(Instruction("LOAD_CONST", const_idx))
                    elif arg_op.kind == "local":
                        local_idx = arg_op.value
                        if local_idx < len(local_names):
                            name = local_names[local_idx]
                            name_idx = self._add_name(names, name)
                            result.append(Instruction("LOAD_NAME", name_idx))
                # PRINT приема един аргумент
                result.append(Instruction("PRINT", None))
        
        elif instr.opcode == IROpcode.BINARY_ADD:
            # BINARY_ADD: събиране
            if len(instr.args) >= 2:
                # Аргументите са вече на стека (в обратен ред)
                result.append(Instruction("BINARY_ADD", None))
        
        elif instr.opcode == IROpcode.JUMP:
            # JUMP: безусловен скок
            if instr.args:
                # Засега placeholder - по-късно ще се поправи с адреси
                result.append(Instruction("JUMP", None))
        
        elif instr.opcode == IROpcode.JUMP_IF_FALSE:
            # JUMP_IF_FALSE: скок ако false
            if instr.args:
                result.append(Instruction("JUMP_IF_FALSE", None))
        
        # TODO: Добави други опкодове
        
        return result
    
    def _add_const(self, constants: List[Any], value: Any) -> int:
        """Добавя константа и връща индекса."""
        try:
            return constants.index(value)
        except ValueError:
            constants.append(value)
            return len(constants) - 1
    
    def _add_name(self, names: List[str], name: str) -> int:
        """Добавя име и връща индекса."""
        try:
            return names.index(name)
        except ValueError:
            names.append(name)
            return len(names) - 1

