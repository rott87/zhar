#!/usr/bin/env python3
"""
Performance and benchmark tests for ЖАР 1.8 optimizations
"""

import pytest
import time
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.optimizer import BytecodeOptimizer, ProfileData
from core.vm import VM


class TestPerformanceBenchmarks:
    """Performance benchmarks for 1.8 optimizations"""
    
    def setup_method(self):
        """Setup performance testing environment"""
        self.optimizer = BytecodeOptimizer()
        self.vm_optimized = VM()
        self.vm_optimized.optimization_enabled = True
        
        self.vm_basic = VM() 
        self.vm_basic.optimization_enabled = False
    
    def test_constant_folding_performance(self):
        """Test constant folding optimization performance"""
        # Create bytecode with many constant operations
        constant_heavy_bytecode = []
        for i in range(100):
            constant_heavy_bytecode.extend([
                ('LOAD_CONST', i),
                ('LOAD_CONST', i + 1),
                ('ADD', None),
                ('LOAD_CONST', 2),
                ('MUL', None),
                ('POP', None)
            ])
        
        # Time optimization
        start_time = time.time()
        optimized_bytecode = self.optimizer.optimize(constant_heavy_bytecode)
        optimization_time = time.time() - start_time
        
        # Optimization should complete quickly
        assert optimization_time < 1.0, "Optimization took too long"
        
        # Should reduce instruction count
        print(f"Original: {len(constant_heavy_bytecode)} instructions")
        print(f"Optimized: {len(optimized_bytecode)} instructions") 
        print(f"Optimization time: {optimization_time:.4f}s")
    
    def test_instruction_cache_performance(self):
        """Test instruction caching performance benefit"""
        cache = self.optimizer.instruction_cache
        
        # Test cache hit performance
        instruction = ('LOAD_VAR', 'test_variable')
        cached_result = "cached_computation_result"
        
        # Prime the cache
        cache[instruction] = cached_result
        
        # Time cache lookups
        start_time = time.time()
        for _ in range(10000):
            result = cache.get(instruction, None)
            assert result == cached_result
        cache_time = time.time() - start_time
        
        print(f"10000 cache lookups: {cache_time:.4f}s")
        assert cache_time < 0.1, "Cache lookups too slow"
    
    def test_profiling_overhead(self):
        """Test profiling overhead impact"""
        profile_data = ProfileData()
        
        # Test function call recording overhead
        start_time = time.time()
        for i in range(1000):
            profile_data.record_function_call(f"function_{i % 10}", 0.001)
        profiling_time = time.time() - start_time
        
        print(f"1000 profile recordings: {profiling_time:.4f}s")
        
        # Profiling should have minimal overhead
        assert profiling_time < 0.1, "Profiling overhead too high"
    
    def test_optimization_effectiveness(self):
        """Test overall optimization effectiveness"""
        # Create a complex bytecode program
        complex_bytecode = [
            ('LOAD_CONST', 1),
            ('LOAD_CONST', 2),
            ('ADD', None),           # Can be folded to LOAD_CONST 3
            ('LOAD_CONST', 3),
            ('MUL', None),           # Can be folded to LOAD_CONST 9
            ('STORE_VAR', 'result'),
            ('LOAD_VAR', 'result'),
            ('LOAD_CONST', 0),
            ('ADD', None),           # Adding 0 can be eliminated
            ('STORE_VAR', 'final'),
            ('LOAD_CONST', 10),
            ('POP', None),           # Dead code
            ('LOAD_CONST', 20),
            ('POP', None),           # Dead code
        ]
        
        optimized = self.optimizer.optimize(complex_bytecode)
        
        # Should eliminate dead code and fold constants
        assert len(optimized) < len(complex_bytecode)
        print(f"Optimization reduced {len(complex_bytecode)} -> {len(optimized)} instructions")
        
        # Specific optimizations should be applied
        const_loads = [inst for inst in optimized if inst[0] == 'LOAD_CONST']
        dead_pops = [inst for inst in optimized if inst[0] == 'POP']
        
        # Should have fewer dead POPs
        original_pops = len([inst for inst in complex_bytecode if inst[0] == 'POP'])
        optimized_pops = len(dead_pops)
        assert optimized_pops <= original_pops


class TestMemoryOptimizations:
    """Memory usage optimization tests"""
    
    def test_module_cache_memory_efficiency(self):
        """Test module caching memory efficiency"""
        from core.modules import ModuleLoader
        
        loader = ModuleLoader()
        
        # Cache should not grow indefinitely
        initial_cache_size = len(loader.loaded_modules)
        
        # Simulate loading many modules
        for i in range(10):
            try:
                # Try to load non-existent modules 
                loader.load_module(f"nonexistent_module_{i}")
            except:
                pass  # Expected to fail
        
        # Cache size should be controlled
        final_cache_size = len(loader.loaded_modules)
        cache_growth = final_cache_size - initial_cache_size
        
        # Should not have cached failed loads
        assert cache_growth == 0, "Cache should not store failed module loads"
    
    def test_error_handler_memory_usage(self):
        """Test error handler memory efficiency"""
        from core.exceptions import ErrorHandler
        
        handler = ErrorHandler()
        
        # Generate many errors
        for i in range(100):
            try:
                # Create different error types
                if i % 3 == 0:
                    handler.handle_error(f"ГрешкаТип: test error {i}")
                elif i % 3 == 1:
                    handler.handle_error(f"ГрешкаИндекс: index error {i}")
                else:
                    handler.handle_error(f"ГрешкаКлюч: key error {i}")
            except:
                pass
        
        # Error handler should not accumulate unbounded state
        # (This test depends on implementation details)
        print("Error handler memory test completed")


class TestConcurrencyAndStability:
    """Test system stability under various conditions"""
    
    def test_optimizer_thread_safety(self):
        """Test optimizer thread safety (basic check)"""
        import threading
        
        optimizer = BytecodeOptimizer()
        results = []
        errors = []
        
        def optimize_worker():
            try:
                bytecode = [('LOAD_CONST', 1), ('LOAD_CONST', 2), ('ADD', None)]
                result = optimizer.optimize(bytecode)
                results.append(result)
            except Exception as e:
                errors.append(e)
        
        # Run multiple optimization threads
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=optimize_worker)
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # Should complete without errors
        assert len(errors) == 0, f"Optimization errors in threads: {errors}"
        assert len(results) == 5, "Not all optimization threads completed"
    
    def test_large_program_handling(self):
        """Test handling of large programs"""
        # Create a large bytecode program
        large_bytecode = []
        
        # Simulate a program with 1000 operations
        for i in range(1000):
            large_bytecode.extend([
                ('LOAD_CONST', i),
                ('STORE_VAR', f'var_{i}'),
                ('LOAD_VAR', f'var_{i}'),
                ('LOAD_CONST', 1),
                ('ADD', None),
                ('POP', None)
            ])
        
        optimizer = BytecodeOptimizer()
        
        # Should handle large programs without crashing
        start_time = time.time()
        try:
            optimized = optimizer.optimize(large_bytecode)
            optimization_time = time.time() - start_time
            
            print(f"Large program optimization: {optimization_time:.4f}s")
            print(f"Instructions: {len(large_bytecode)} -> {len(optimized)}")
            
            # Should complete in reasonable time
            assert optimization_time < 5.0, "Large program optimization too slow"
            
        except Exception as e:
            pytest.fail(f"Large program optimization failed: {e}")


class TestRegressionTests:
    """Regression tests for known issues and edge cases"""
    
    def test_empty_bytecode_optimization(self):
        """Test optimization of empty bytecode"""
        optimizer = BytecodeOptimizer()
        
        empty_bytecode = []
        optimized = optimizer.optimize(empty_bytecode)
        
        assert optimized == [], "Empty bytecode should remain empty"
    
    def test_single_instruction_optimization(self):
        """Test optimization of single instruction"""
        optimizer = BytecodeOptimizer()
        
        single_instruction = [('LOAD_CONST', 42)]
        optimized = optimizer.optimize(single_instruction)
        
        # Single instruction should not be removed
        assert len(optimized) == 1
        assert optimized[0] == ('LOAD_CONST', 42)
    
    def test_malformed_bytecode_handling(self):
        """Test handling of malformed bytecode"""
        optimizer = BytecodeOptimizer()
        
        # Various malformed bytecode patterns
        malformed_cases = [
            [('INVALID_OP', None)],
            [('LOAD_CONST',)],  # Missing operand
            [(None, 'value')],  # None opcode
            [('ADD', 'unexpected_string_operand')],
        ]
        
        for malformed_bytecode in malformed_cases:
            try:
                result = optimizer.optimize(malformed_bytecode)
                # Should either handle gracefully or raise appropriate error
                print(f"Malformed bytecode handled: {malformed_bytecode} -> {result}")
            except Exception as e:
                # Should raise appropriate error, not crash
                print(f"Malformed bytecode error (expected): {e}")
                assert "optimization" in str(e).lower() or "bytecode" in str(e).lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])