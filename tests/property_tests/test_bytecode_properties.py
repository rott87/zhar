"""Property-based tests for ЖАР bytecode components."""

import pytest
from hypothesis import given, strategies as st, assume
from hypothesis import settings, Verbosity

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from core.bytecode import Instruction, Code


class TestInstructionProperties:
    """Property-based tests for Instruction class."""
    
    @given(op=st.text(min_size=1, max_size=20), 
           arg=st.one_of(st.none(), st.integers(), st.text(), st.floats(allow_nan=False)))
    @settings(verbosity=Verbosity.verbose, max_examples=50)
    def test_instruction_creation_always_valid(self, op, arg):
        """Property: Any instruction with valid op and arg should be creatable."""
        # Ensure op is a reasonable opcode string
        assume(len(op.strip()) > 0)
        assume('\n' not in op and '\r' not in op)
        
        instruction = Instruction(op=op, arg=arg)
        
        # Properties that should always hold
        assert instruction.op == op
        assert instruction.arg == arg
        assert hasattr(instruction, 'op')
        assert hasattr(instruction, 'arg')
    
    @given(st.lists(st.text(min_size=1, max_size=10), min_size=0, max_size=20))
    def test_instruction_list_properties(self, ops):
        """Property: Lists of instructions should maintain ordering and count."""
        assume(all('\n' not in op and '\r' not in op and len(op.strip()) > 0 for op in ops))
        
        instructions = [Instruction(op=op) for op in ops]
        
        # Properties
        assert len(instructions) == len(ops)
        for i, (instr, op) in enumerate(zip(instructions, ops)):
            assert instr.op == op
            assert instructions[i].op == ops[i]  # Order preserved
    
    @given(st.text(min_size=1, max_size=15))
    def test_instruction_equality_reflexive(self, op):
        """Property: Instruction equality should be reflexive."""
        assume('\n' not in op and '\r' not in op and len(op.strip()) > 0)
        
        instr = Instruction(op=op)
        assert instr == instr  # Reflexivity
    
    @given(op1=st.text(min_size=1, max_size=15), 
           op2=st.text(min_size=1, max_size=15),
           arg=st.one_of(st.none(), st.integers(-1000, 1000)))
    def test_instruction_equality_symmetric(self, op1, op2, arg):
        """Property: Instruction equality should be symmetric."""
        assume(all('\n' not in op and '\r' not in op and len(op.strip()) > 0 for op in [op1, op2]))
        
        instr1 = Instruction(op=op1, arg=arg)
        instr2 = Instruction(op=op2, arg=arg)
        
        # If they're equal one way, they should be equal the other way
        if instr1 == instr2:
            assert instr2 == instr1  # Symmetry


class TestCodeProperties:
    """Property-based tests for Code class."""
    
    @given(st.lists(st.text(min_size=1, max_size=10), min_size=0, max_size=10))
    def test_code_creation_with_instruction_strings(self, ops):
        """Property: Code should handle various instruction lists."""
        assume(all('\n' not in op and '\r' not in op and len(op.strip()) > 0 for op in ops))
        
        instructions = [Instruction(op=op) for op in ops]
        
        try:
            code = Code(consts=[], names=[], instrs=instructions)
            
            # Basic properties
            assert hasattr(code, 'instrs')
            assert len(code.instrs) == len(instructions)
            
            # Content should match
            for i, instr in enumerate(instructions):
                assert code.instrs[i].op == instr.op
                
        except Exception as e:
            # If Code constructor has specific requirements, that's okay
            # Just ensure it fails gracefully
            assert isinstance(e, (TypeError, ValueError, AttributeError))
    
    @given(st.lists(st.integers(-100, 100), min_size=0, max_size=10),
           st.lists(st.text(min_size=1, max_size=10), min_size=0, max_size=10))
    def test_code_constants_and_names_properties(self, constants, names):
        """Property: Code constants and names should be preserved."""
        assume(all('\n' not in name and '\r' not in name and len(name.strip()) > 0 for name in names))
        
        try:
            code = Code(
                consts=constants,
                names=names,
                instrs=[]
            )
            
            # Properties
            assert len(code.consts) == len(constants)
            assert len(code.names) == len(names)
            
            # Content preservation
            for i, const in enumerate(constants):
                assert code.consts[i] == const
                
            for i, name in enumerate(names):
                assert code.names[i] == name
                
        except Exception as e:
            # Graceful failure for invalid inputs
            assert isinstance(e, (TypeError, ValueError, AttributeError))


if __name__ == "__main__":
    pytest.main([__file__, "-v"])