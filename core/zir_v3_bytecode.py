"""
Bytecode компилатор за IR v3
=============================

Компилира IR v3 структури към VM bytecode.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .zir_v3 import (
    ProgramIR, FunctionIR, BasicBlockIR, IRInstruction,
    IROpcode, IROperand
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
        self.build_function_table()
        
        for func_name, func in self.program.functions.items():
            code_obj = self.compile_function(func)
            self.code_objects.append(code_obj)
        
        function_codes = {
            name: self.code_objects[self.function_index[name]] 
            for name in self.function_index.keys()
        }
        
        new_code_objects = []
        for func_name, func in self.program.functions.items():
            code = self._compile_function_with_codes(func, function_codes)
            new_code_objects.append(code)
        
        self.code_objects = new_code_objects
        
        if self.program.entrypoint and self.program.entrypoint in self.program.functions:
            entry_idx = self.function_index[self.program.entrypoint]
            return self.code_objects[entry_idx]
        
        if self.code_objects:
            return self.code_objects[0]
        
        return Code([], [], [], name="<empty>")
    
    def _compile_function_with_codes(self, func: FunctionIR, 
                                     function_codes: Dict[str, Code]) -> Code:
        """Компилира функция с правилните function_codes за MAKE_FUNCTION."""
        constants: List[Any] = []
        names: List[str] = []
        instructions: List[Instruction] = []
        
        local_names = [local.name for local in func.locals]
        param_names = [param.name for param in func.params]
        all_names = param_names + local_names
        
        if func.entry_block:
            for block in func.blocks:
                for instr in block.instructions:
                    compiled = self.compile_instruction(
                        instr, constants, names, all_names, function_codes
                    )
                    if compiled:
                        instructions.extend(compiled)
        
        if not instructions or instructions[-1].op != "RETURN":
            instructions.append(Instruction("RETURN", None))
        
        return Code(
            consts=constants,
            names=names,
            instrs=instructions,
            argnames=param_names,
            name=func.name
        )
    
    def get_function_code(self, func_name: str) -> Optional[Code]:
        """Връща Code обект за функция по име."""
        if func_name in self.function_index:
            idx = self.function_index[func_name]
            if idx < len(self.code_objects):
                return self.code_objects[idx]
        return None
    
    def compile_function(self, func: FunctionIR) -> Code:
        """Компилира функция към bytecode."""
        constants: List[Any] = []
        names: List[str] = []
        instructions: List[Instruction] = []
        
        local_names = [local.name for local in func.locals]
        param_names = [param.name for param in func.params]
        all_names = param_names + local_names
        
        function_codes = {}
        for name, idx in self.function_index.items():
            if idx < len(self.code_objects):
                function_codes[name] = self.code_objects[idx]
        
        if func.entry_block:
            for block in func.blocks:
                for instr in block.instructions:
                    compiled = self.compile_instruction(
                        instr, constants, names, all_names, function_codes
                    )
                    if compiled:
                        instructions.extend(compiled)
        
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
                           local_names: List[str],
                           function_codes: Optional[Dict[str, Code]] = None) -> List[Instruction]:
        """Компилира IR инструкция към bytecode."""
        result: List[Instruction] = []
        
        if instr.opcode == IROpcode.LOAD_CONST:
            if instr.args:
                const_op = instr.args[0]
                if const_op.kind == "const":
                    const_idx = self._add_const(constants, const_op.value)
                    result.append(Instruction("LOAD_CONST", const_idx))
        
        elif instr.opcode == IROpcode.LOAD_GLOBAL:
            if instr.args:
                global_op = instr.args[0]
                if global_op.kind == "global":
                    name = global_op.value
                    name_idx = self._add_name(names, name)
                    result.append(Instruction("LOAD_NAME", name_idx))
        
        elif instr.opcode == IROpcode.LOAD_LOCAL:
            if instr.args:
                local_op = instr.args[0]
                if local_op.kind == "local":
                    local_idx = local_op.value
                    if local_idx < len(local_names):
                        name = local_names[local_idx]
                        name_idx = self._add_name(names, name)
                        result.append(Instruction("LOAD_NAME", name_idx))
                elif local_op.kind == "param":
                    param_name = local_op.value
                    name_idx = self._add_name(names, param_name)
                    result.append(Instruction("LOAD_NAME", name_idx))
        
        elif instr.opcode == IROpcode.STORE_GLOBAL:
            if len(instr.args) >= 2:
                value_op = instr.args[0]
                global_op = instr.args[1]
                
                if value_op.kind == "func":
                    if global_op.kind == "global":
                        name = global_op.value
                        name_idx = self._add_name(names, name)
                        result.append(Instruction("STORE_NAME", name_idx))
                else:
                    self._load_operand(value_op, constants, names, local_names, result)
                    if global_op.kind == "global":
                        name = global_op.value
                        name_idx = self._add_name(names, name)
                        result.append(Instruction("STORE_NAME", name_idx))
            elif len(instr.args) == 1:
                global_op = instr.args[0]
                if global_op.kind == "global":
                    name = global_op.value
                    name_idx = self._add_name(names, name)
                    result.append(Instruction("STORE_NAME", name_idx))
        
        elif instr.opcode == IROpcode.STORE_LOCAL:
            if len(instr.args) >= 2:
                value_op = instr.args[0]
                local_op = instr.args[1]
                
                self._load_operand(value_op, constants, names, local_names, result)
                
                if local_op.kind == "local":
                    local_idx = local_op.value
                    if local_idx < len(local_names):
                        name = local_names[local_idx]
                        name_idx = self._add_name(names, name)
                        result.append(Instruction("STORE_NAME", name_idx))
            elif len(instr.args) == 1:
                local_op = instr.args[0]
                if local_op.kind == "local":
                    local_idx = local_op.value
                    if local_idx < len(local_names):
                        name = local_names[local_idx]
                        name_idx = self._add_name(names, name)
                        result.append(Instruction("STORE_NAME", name_idx))
        
        elif instr.opcode == IROpcode.CALL:
            if instr.args:
                func_op = instr.args[0]
                arg_ops = instr.args[1:] if len(instr.args) > 1 else []
                
                for arg_op in reversed(arg_ops):
                    self._load_operand(arg_op, constants, names, local_names, result)
                
                if func_op.kind == "func":
                    func_name = func_op.value
                    name_idx = self._add_name(names, func_name)
                    result.append(Instruction("LOAD_NAME", name_idx))
                elif func_op.kind == "temp":
                    pass
                else:
                    self._load_operand(func_op, constants, names, local_names, result)
                
                result.append(Instruction("CALL", len(arg_ops)))
        
        elif instr.opcode == IROpcode.RETURN:
            if instr.args:
                return_op = instr.args[0]
                self._load_operand(return_op, constants, names, local_names, result)
            result.append(Instruction("RETURN", None))
        
        elif instr.opcode == IROpcode.PRINT:
            if instr.args:
                for arg_op in reversed(instr.args):
                    self._load_operand(arg_op, constants, names, local_names, result)
                result.append(Instruction("PRINT", None))
        
        elif instr.opcode == IROpcode.BINARY_ADD:
            if len(instr.args) >= 2:
                self._compile_binary_op(instr.args[0], instr.args[1], 
                                      constants, names, local_names, result)
                result.append(Instruction("BINARY_ADD", None))
        
        elif instr.opcode == IROpcode.BINARY_SUB:
            if len(instr.args) >= 2:
                self._compile_binary_op(instr.args[0], instr.args[1], 
                                      constants, names, local_names, result)
                result.append(Instruction("BINARY_SUB", None))
        
        elif instr.opcode == IROpcode.BINARY_MUL:
            if len(instr.args) >= 2:
                self._compile_binary_op(instr.args[0], instr.args[1], 
                                      constants, names, local_names, result)
                result.append(Instruction("BINARY_MUL", None))
        
        elif instr.opcode == IROpcode.BINARY_DIV:
            if len(instr.args) >= 2:
                self._compile_binary_op(instr.args[0], instr.args[1], 
                                      constants, names, local_names, result)
                result.append(Instruction("BINARY_DIV", None))
        
        elif instr.opcode == IROpcode.JUMP:
            result.append(Instruction("JUMP", None))
        
        elif instr.opcode == IROpcode.JUMP_IF_FALSE:
            result.append(Instruction("JUMP_IF_FALSE", None))
        
        elif instr.opcode == IROpcode.MAKE_FUNCTION:
            if instr.args and function_codes:
                func_op = instr.args[0]
                if func_op.kind == "func":
                    func_name = func_op.value
                    if func_name in function_codes:
                        func_code = function_codes[func_name]
                        const_idx = self._add_const(constants, func_code)
                        result.append(Instruction("MAKE_FUNCTION", const_idx))
        
        return result
    
    def _compile_binary_op(self, left_op: IROperand, right_op: IROperand,
                          constants: List[Any], names: List[str],
                          local_names: List[str], result: List[Instruction]) -> None:
        """Компилира бинарна операция - зарежда операндите на стека."""
        self._load_operand(right_op, constants, names, local_names, result)
        self._load_operand(left_op, constants, names, local_names, result)
    
    def _load_operand(self, operand: IROperand, constants: List[Any],
                     names: List[str], local_names: List[str],
                     result: List[Instruction]) -> None:
        """Зарежда операнд на стека."""
        if operand.kind == "const":
            const_idx = self._add_const(constants, operand.value)
            result.append(Instruction("LOAD_CONST", const_idx))
        elif operand.kind == "local":
            local_idx = operand.value
            if local_idx < len(local_names):
                name = local_names[local_idx]
                name_idx = self._add_name(names, name)
                result.append(Instruction("LOAD_NAME", name_idx))
        elif operand.kind == "temp":
            pass
    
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
