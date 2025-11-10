"""
Property-based and fuzz tests for VM.

Extends existing property tests with fuzz testing capabilities.
"""
import pytest
from hypothesis import given, strategies as st
from core.vm import VM


@pytest.mark.property
@pytest.mark.fuzz
class TestVMFuzzProperties:
    """Fuzz tests for VM with property-based testing."""
    
    @given(st.lists(st.integers(min_value=0, max_value=255), min_size=1, max_size=1000))
    def test_vm_handles_arbitrary_bytecode(self, bytecode):
        """VM should handle arbitrary bytecode without crashing."""
        vm = VM()
        try:
            for op in bytecode:
                vm.step(op)
            # Should not raise unhandled exceptions
        except (ValueError, IndexError, RuntimeError):
            # Expected for invalid bytecode
            pass
        except Exception as e:
            pytest.fail(f"VM crashed on bytecode: {bytecode[:10]}... Error: {e}")
    
    @given(st.lists(st.integers(min_value=0, max_value=255), min_size=1, max_size=100))
    def test_vm_idempotency(self, bytecode):
        """VM should produce consistent results for same bytecode."""
        vm1 = VM()
        vm2 = VM()
        
        try:
            for op in bytecode:
                vm1.step(op)
            
            for op in bytecode:
                vm2.step(op)
            
            # Stack states should be equivalent
            assert len(vm1.stack) == len(vm2.stack), "VM not idempotent"
        except (ValueError, IndexError, RuntimeError):
            # Expected for invalid bytecode
            pass
    
    @given(st.lists(st.integers(min_value=0, max_value=255), min_size=1, max_size=1000))
    def test_vm_reset_consistency(self, bytecode):
        """VM reset should restore initial state."""
        vm = VM()
        initial_stack_size = len(vm.stack)
        initial_frame_count = len(vm.frames)
        
        try:
            for op in bytecode:
                vm.step(op)
            
            vm.reset()
            
            # Should be back to initial state
            assert len(vm.stack) == initial_stack_size, "VM reset failed"
            assert len(vm.frames) == initial_frame_count, "VM reset failed"
        except (ValueError, IndexError, RuntimeError):
            # Expected for invalid bytecode
            pass


@pytest.mark.property
@pytest.mark.fuzz
class TestVMEdgeCases:
    """Edge case fuzz tests for VM."""
    
    @given(st.lists(st.integers(min_value=0, max_value=255), min_size=0, max_size=10))
    def test_vm_handles_empty_bytecode(self, bytecode):
        """VM should handle empty bytecode."""
        vm = VM()
        try:
            for op in bytecode:
                vm.step(op)
            # Should not crash
            assert True
        except Exception as e:
            pytest.fail(f"VM crashed on empty/short bytecode. Error: {e}")
    
    @given(st.lists(st.integers(min_value=0, max_value=255), min_size=1000, max_size=10000))
    def test_vm_handles_large_bytecode(self, bytecode):
        """VM should handle large bytecode without memory issues."""
        vm = VM()
        try:
            for op in bytecode:
                vm.step(op)
            # Should not crash or hang
            assert True
        except (ValueError, IndexError, RuntimeError, MemoryError):
            # Expected for very large invalid bytecode
            pass
        except Exception as e:
            pytest.fail(f"VM crashed on large bytecode. Error: {e}")

