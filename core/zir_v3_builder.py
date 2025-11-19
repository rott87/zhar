"""
IR Builder за ZIR v3
====================

API за построяване на IR v3 структури програмно.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .zir_v3 import (
    IRType, IRTypeKind, IROpcode, IROperand,
    IRInstruction, BasicBlockIR, FunctionIR, ProgramIR,
    ParamIR, LocalIR, GlobalIR
)


class IRBuilder:
    """Builder за построяване на IR v3 структури."""
    
    def __init__(self):
        """Инициализира нов IR builder."""
        self.program = ProgramIR()
        self.current_function: Optional[FunctionIR] = None
        self.current_block: Optional[BasicBlockIR] = None
        self._temp_counter = 0  # Брояч за временни променливи
    
    def new_function(self, name: str, params: Optional[List[tuple[str, IRType]]] = None) -> FunctionIR:
        """Създава нова функция в IR.
        
        Args:
            name: Име на функцията
            params: Списък от (име, тип) tuples за параметрите
            
        Returns:
            Създадената FunctionIR
        """
        func = FunctionIR(name)
        
        # Добави параметрите
        if params:
            for idx, (param_name, param_type) in enumerate(params):
                func.params.append(ParamIR(param_name, param_type, idx))
        else:
            params = []
        
        # Създай entry block
        entry_block = func.new_block(f"{name}_entry")
        func.entry_block = entry_block
        
        # Регистрирай функцията
        self.program.functions[name] = func
        
        # Задай като текуща функция
        self.current_function = func
        self.current_block = entry_block
        
        return func
    
    def emit(self, opcode: IROpcode, args: Optional[List[IROperand]] = None, 
             result: Optional[IROperand] = None, 
             debug_span: Optional[tuple[int, int, int, int]] = None) -> IRInstruction:
        """Емитира IR инструкция в текущия блок.
        
        Args:
            opcode: Опкод на инструкцията
            args: Списък от операнди (аргументи)
            result: Резултатен операнд (ако има)
            debug_span: Debug информация за позиция в сорса
            
        Returns:
            Създадената IRInstruction
            
        Raises:
            RuntimeError: Ако няма активен блок
        """
        if self.current_block is None:
            raise RuntimeError("Няма активен блок. Използвайте new_function() или set_block() първо.")
        
        if args is None:
            args = []
        
        instr = IRInstruction(
            opcode=opcode,
            args=args,
            result=result,
            debug_span=debug_span
        )
        
        self.current_block.add(instr)
        return instr
    
    def set_block(self, block: BasicBlockIR) -> None:
        """Задава текущия блок.
        
        Args:
            block: Блокът, който да стане текущ
        """
        self.current_block = block
    
    def new_temp(self, ir_type: IRType = None) -> IROperand:
        """Създава нов временен операнд.
        
        Args:
            ir_type: Типът на временния операнд (по подразбиране ANY)
            
        Returns:
            Нов IROperand с kind="temp"
        """
        if ir_type is None:
            ir_type = IRType(IRTypeKind.ANY)
        
        temp_idx = self._temp_counter
        self._temp_counter += 1
        
        return IROperand("temp", temp_idx, ir_type)
    
    def const_operand(self, value: Any, ir_type: Optional[IRType] = None) -> IROperand:
        """Създава операнд за константа.
        
        Args:
            value: Стойността на константата
            ir_type: Типът (ако None, се опитва да се инференцира)
            
        Returns:
            IROperand с kind="const"
        """
        if ir_type is None:
            # Инференция на тип от стойността
            if isinstance(value, int):
                ir_type = IRType(IRTypeKind.INT)
            elif isinstance(value, float):
                ir_type = IRType(IRTypeKind.FLOAT)
            elif isinstance(value, bool):
                ir_type = IRType(IRTypeKind.BOOL)
            elif isinstance(value, str):
                ir_type = IRType(IRTypeKind.STRING)
            else:
                ir_type = IRType(IRTypeKind.ANY)
        
        return IROperand("const", value, ir_type)
    
    def global_operand(self, name: str, ir_type: IRType = None) -> IROperand:
        """Създава операнд за глобална променлива.
        
        Args:
            name: Името на глобалната променлива
            ir_type: Типът (по подразбиране ANY)
            
        Returns:
            IROperand с kind="global"
        """
        if ir_type is None:
            ir_type = IRType(IRTypeKind.ANY)
        
        # Уверете се, че глобалната променлива е в програмата
        if name not in self.program.globals:
            self.program.globals[name] = GlobalIR(name, None, ir_type)
        
        return IROperand("global", name, ir_type)
    
    def local_operand(self, name: str, ir_type: IRType = None) -> IROperand:
        """Създава операнд за локална променлива.
        
        Args:
            name: Името на локалната променлива
            ir_type: Типът (по подразбиране ANY)
            
        Returns:
            IROperand с kind="local"
        """
        if ir_type is None:
            ir_type = IRType(IRTypeKind.ANY)
        
        if self.current_function is None:
            raise RuntimeError("Няма активна функция за локални променливи.")
        
        # Проверка дали локалната променлива вече съществува
        for local in self.current_function.locals:
            if local.name == name:
                return IROperand("local", local.index, ir_type)
        
        # Създай нова локална променлива
        local_idx = len(self.current_function.locals)
        local = LocalIR(name, ir_type, local_idx)
        self.current_function.locals.append(local)
        
        return IROperand("local", local_idx, ir_type)
    
    def param_operand(self, param_name: str) -> IROperand:
        """Създава операнд за параметър на функция.
        
        Args:
            param_name: Името на параметъра
            
        Returns:
            IROperand с kind="param"
            
        Raises:
            RuntimeError: Ако параметърът не съществува
        """
        if self.current_function is None:
            raise RuntimeError("Няма активна функция за параметри.")
        
        for param in self.current_function.params:
            if param.name == param_name:
                return IROperand("param", param.index, param.ir_type)
        
        raise RuntimeError(f"Параметър '{param_name}' не съществува във функцията '{self.current_function.name}'")

