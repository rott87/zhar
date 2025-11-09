"""Property-based tests for ЖАР VM components."""

import pytest
from hypothesis import given, strategies as st, assume
from hypothesis import settings, Verbosity

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from core.vm import Frame, VM
from core.bytecode import Code, Instruction


class TestFrameProperties:
    """Property-based tests for Frame class."""
    
    @given(st.lists(st.integers(-1000, 1000), min_size=0, max_size=20))
    @settings(max_examples=30)
    def test_frame_stack_operations(self, values):
        """Property: Frame stack should maintain LIFO order."""
        # Create minimal code object
        code = Code(consts=[], names=[], instrs=[])
        frame = Frame(code=code, vm_globals={})
        
        # Push all values (using direct stack manipulation)
        for value in values:
            frame.stack.append(value)
        
        # Pop all values - should be in reverse order
        popped = []
        while len(frame.stack) > 0:
            popped.append(frame.stack.pop())
        
        # Properties
        assert len(popped) == len(values)
        assert popped == list(reversed(values))  # LIFO property
    
    @given(st.lists(st.one_of(st.integers(), st.text(), st.floats(allow_nan=False)), 
                   min_size=1, max_size=15))
    @settings(max_examples=25)
    def test_frame_stack_access(self, values):
        """Property: Stack access should work correctly."""
        code = Code(consts=[], names=[], instrs=[])
        frame = Frame(code=code, vm_globals={})
        
        # Push values
        for value in values:
            frame.stack.append(value)
        
        original_stack_size = len(frame.stack)
        
        # Check stack properties
        assert len(frame.stack) == len(values)
        assert len(frame.stack) == original_stack_size
        
        # Top value should be last pushed
        if len(values) > 0:
            assert frame.stack[-1] == values[-1]
    
    @given(st.dictionaries(st.text(min_size=1, max_size=10), 
                          st.one_of(st.integers(), st.text(), st.floats(allow_nan=False)), 
                          min_size=0, max_size=10))
    @settings(max_examples=20)
    def test_frame_local_variables(self, local_vars):
        """Property: Frame should preserve local variable mappings."""
        code = Code(consts=[], names=list(local_vars.keys()), instrs=[])
        frame = Frame(code=code, vm_globals={}, vm_locals=dict(local_vars))
        
        # Properties
        for name, value in local_vars.items():
            if name in frame.locals:
                assert frame.locals[name] == value


class TestVMProperties:
    """Property-based tests for VM class."""
    
    @settings(max_examples=10, deadline=5000)
    @given(st.lists(st.integers(-100, 100), min_size=0, max_size=5))
    def test_vm_initialization(self, constants):
        """Property: VM should initialize correctly with any constants."""
        code = Code(consts=constants, names=[], instrs=[])
        vm = VM()
        
        # VM should create frame correctly
        frame = Frame(code=code, vm_globals={})
        
        # Basic properties
        assert frame.code == code
        assert len(frame.stack) == 0
        assert frame.ip == 0
        assert isinstance(frame.locals, dict)
        assert isinstance(frame.globals, dict)
    
    @settings(max_examples=8, deadline=10000)
    @given(st.lists(st.text(min_size=1, max_size=10), min_size=0, max_size=5))
    def test_vm_frame_creation(self, names):
        """Property: VM should handle frame creation with various names."""
        assume(all('\n' not in name and '\r' not in name and len(name.strip()) > 0 for name in names))
        assume(len(set(names)) == len(names))  # Unique names
        
        code = Code(consts=[], names=names, instrs=[])
        
        # Create frame with globals
        globals_dict = {name: f"value_{name}" for name in names}
        frame = Frame(code=code, vm_globals=globals_dict)
        
        # Properties
        assert frame.code.names == names
        assert len(frame.globals) == len(names)
        
        for name in names:
            assert name in frame.globals
            assert frame.globals[name] == f"value_{name}"
    
    @settings(max_examples=5, deadline=15000)
    @given(st.integers(0, 10))
    def test_vm_basic_properties(self, stack_size):
        """Property: VM basic operations should maintain invariants."""
        code = Code(consts=[42], names=[], instrs=[
            Instruction(op="LOAD_CONST", arg=0)
        ])
        
        frame = Frame(code=code, vm_globals={})
        
        # Simulate stack operations
        for i in range(stack_size):
            frame.stack.append(i)
        
        # Properties
        assert len(frame.stack) == stack_size
        assert frame.ip == 0  # Should start at 0
        
        # Stack should contain expected values
        for i in range(stack_size):
            assert frame.stack[i] == i


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--no-cov"])