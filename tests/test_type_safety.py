"""Type safety tests for enhanced ЖАР components."""

import pytest
from typing import Any

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from core.enhanced_types import (
    TypedFrame,
    TypedInstruction, 
    TypedZharError,
    ZharValue,
    ZharObject,
    ZharIterable
)
from core.bytecode import Code, Instruction


class TestTypeSafety:
    """Test enhanced type safety features."""
    
    def test_typed_frame_operations(self):
        """Test TypedFrame with proper type checking."""
        code = Code(consts=[42], names=["x"], instrs=[])
        frame = TypedFrame(code, {}, {"x": 10})
        
        # Type-safe stack operations
        frame.push(42)
        frame.push("hello")
        frame.push(True)
        
        assert frame.pop() is True
        assert frame.pop() == "hello"
        assert frame.peek() == 42
        assert frame.pop() == 42
        
        # Test error handling
        with pytest.raises(RuntimeError, match="empty stack"):
            frame.pop()
        
        with pytest.raises(RuntimeError, match="out of bounds"):
            frame.peek()
    
    def test_typed_instruction_validation(self):
        """Test TypedInstruction with validation."""
        # Valid instructions
        instr1 = TypedInstruction("LOAD_CONST", 42)
        instr2 = TypedInstruction("LOAD_NAME", "x")
        instr3 = TypedInstruction("RETURN")
        
        assert instr1.op == "LOAD_CONST"
        assert instr1.arg == 42
        assert instr3.arg is None
        
        # Test equality
        instr4 = TypedInstruction("LOAD_CONST", 42)
        assert instr1 == instr4
        assert instr1 != instr2
        
        # Test validation
        with pytest.raises(ValueError, match="non-empty string"):
            TypedInstruction("")
        
        with pytest.raises(ValueError, match="non-empty string"):
            TypedInstruction("   ")
    
    def test_typed_error_context(self):
        """Test TypedZharError with context."""
        error = TypedZharError(
            "Type mismatch",
            error_type="type",
            expected_type="int",
            actual_type="str"
        )
        
        assert error.error_type == "type"
        assert error.expected_type == "int" 
        assert error.actual_type == "str"
        
        # Add context
        error.add_context("variable", "x")
        error.add_context("line", 42)
        
        assert error.context["variable"] == "x"
        assert error.context["line"] == 42
    
    def test_zhar_value_types(self):
        """Test ZharValue type checking."""
        valid_values: list[ZharValue] = [
            42,           # int
            3.14,         # float
            "hello",      # str
            True,         # bool
            [1, 2, 3],    # list
            {"x": 1},     # dict
            None          # None
        ]
        
        for value in valid_values:
            # All these should be valid ZharValue types
            frame = TypedFrame(
                Code(consts=[], names=[], instrs=[]),
                {},
                {}
            )
            frame.push(value)
            assert frame.pop() == value
    
    def test_protocol_compatibility(self):
        """Test protocol-based type checking."""
        
        class MockZharObject:
            def __str__(self) -> str:
                return "mock"
            
            def __repr__(self) -> str:
                return "MockZharObject()"
        
        class MockZharIterable:
            def __iter__(self):
                return MockZharIterator()
        
        class MockZharIterator:
            def __init__(self):
                self.count = 0
            
            def __next__(self):
                if self.count >= 3:
                    raise StopIteration
                self.count += 1
                return self.count
            
            def __iter__(self):
                return self
        
        # Test protocol compliance
        obj = MockZharObject()
        assert isinstance(obj, ZharObject)
        
        iterable = MockZharIterable()
        assert isinstance(iterable, ZharIterable)
        
        iterator = MockZharIterator()
        items = list(iterator)
        assert items == [1, 2, 3]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])