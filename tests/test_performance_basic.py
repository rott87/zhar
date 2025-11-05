#!/usr/bin/env python3
"""
Simple performance tests for ЖАР 1.8 optimizations
"""

import pytest
import time
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.optimizer import BytecodeOptimizer, ProfileData


class TestBasicPerformance:
    """Basic performance tests"""
    
    def setup_method(self):
        """Setup performance testing environment"""
        self.optimizer = BytecodeOptimizer()
        self.profile_data = ProfileData()
    
    def test_optimizer_creation(self):
        """Test optimizer creation performance"""
        start_time = time.time()
        
        for _ in range(100):
            optimizer = BytecodeOptimizer()
            assert optimizer is not None
        
        creation_time = time.time() - start_time
        print(f"100 optimizer creations: {creation_time:.4f}s")
        
        # Should create optimizers quickly
        assert creation_time < 1.0, "Optimizer creation too slow"
    
    def test_profile_data_performance(self):
        """Test profiling data collection performance"""
        start_time = time.time()
        
        # Record function calls
        for i in range(1000):
            self.profile_data.record_function_call(f"func_{i % 10}")
        
        recording_time = time.time() - start_time
        print(f"1000 profile recordings: {recording_time:.4f}s")
        
        # Should have minimal overhead
        assert recording_time < 0.5, "Profile recording too slow"
    
    def test_optimizer_settings(self):
        """Test optimizer configuration performance"""
        start_time = time.time()
        
        # Test changing optimization settings
        for _ in range(1000):
            self.optimizer.optimizations_enabled['constant_folding'] = True
            self.optimizer.optimizations_enabled['dead_code_elimination'] = False
            self.optimizer.optimizations_enabled['instruction_combining'] = True
        
        config_time = time.time() - start_time
        print(f"1000 config changes: {config_time:.4f}s")
        
        assert config_time < 0.1, "Configuration changes too slow"
    
    def test_profile_data_stats_generation(self):
        """Test profile statistics generation"""
        # Add some test data
        for i in range(50):
            func_name = f"test_function_{i % 5}"
            self.profile_data.record_function_call(func_name)
        
        start_time = time.time()
        report = self.profile_data.get_report()
        stats_time = time.time() - start_time
        
        print(f"Report generation: {stats_time:.4f}s")
        print(f"Generated report length: {len(report)} chars")
        
        assert stats_time < 0.1, "Report generation too slow"
        assert len(report) > 0, "Should generate some report"


class TestMemoryEfficiency:
    """Memory efficiency tests"""
    
    def test_optimizer_memory_usage(self):
        """Test optimizer memory efficiency"""
        import gc
        
        # Force garbage collection
        gc.collect()
        initial_objects = len(gc.get_objects())
        
        # Create many optimizers
        optimizers = []
        for _ in range(100):
            optimizers.append(BytecodeOptimizer())
        
        # Check memory growth
        after_creation = len(gc.get_objects())
        memory_growth = after_creation - initial_objects
        
        print(f"Memory objects increased by: {memory_growth}")
        
        # Cleanup
        del optimizers
        gc.collect()
        final_objects = len(gc.get_objects())
        
        print(f"Objects after cleanup: {final_objects}")
        
        # Memory should be mostly cleaned up
        final_growth = final_objects - initial_objects
        assert final_growth < memory_growth, "Memory should be cleaned up"
    
    def test_profile_data_memory_efficiency(self):
        """Test profile data memory efficiency"""
        import gc
        
        gc.collect()
        initial_objects = len(gc.get_objects())
        
        # Create profile data and add many records
        profiler = ProfileData()
        for i in range(1000):
            profiler.record_function_call(f"func_{i % 20}")
        
        after_profiling = len(gc.get_objects())
        memory_growth = after_profiling - initial_objects
        
        print(f"Profile data memory growth: {memory_growth} objects")
        
        # Should not grow excessively
        assert memory_growth < 2000, "Profile data using too much memory"


class TestStressTests:
    """Stress tests for system components"""
    
    def test_many_optimizations(self):
        """Test creating many optimizers without issues"""
        optimizers = []
        
        try:
            for i in range(1000):
                optimizer = BytecodeOptimizer()
                optimizers.append(optimizer)
                
                # Test basic functionality
                assert optimizer.optimizations_enabled['constant_folding'] in [True, False]
            
            print(f"Created {len(optimizers)} optimizers successfully")
            
        except Exception as e:
            pytest.fail(f"Failed to create many optimizers: {e}")
    
    def test_large_profile_dataset(self):
        """Test handling large profiling datasets"""
        profiler = ProfileData()
        
        # Add large number of function calls
        start_time = time.time()
        
        for i in range(10000):
            func_name = f"function_{i % 100}"
            profiler.record_function_call(func_name)
        
        recording_time = time.time() - start_time
        
        # Generate report
        stats_start = time.time()
        report = profiler.get_report()
        stats_time = time.time() - stats_start
        
        print(f"Recorded 10000 calls in: {recording_time:.4f}s")
        print(f"Generated report in: {stats_time:.4f}s")
        print(f"Report length: {len(report)} chars")
        
        # Should handle large datasets efficiently
        assert recording_time < 2.0, "Large dataset recording too slow"
        assert stats_time < 1.0, "Large dataset report generation too slow"
        assert len(report) > 0, "Should generate valid report"


class TestConcurrencyBasics:
    """Basic concurrency tests"""
    
    def test_optimizer_thread_safety_basic(self):
        """Basic test of optimizer in multiple threads"""
        import threading
        
        results = []
        errors = []
        
        def worker():
            try:
                optimizer = BytecodeOptimizer()
                # Just test creation and basic access
                assert optimizer.optimizations_enabled is not None
                results.append("success")
            except Exception as e:
                errors.append(str(e))
        
        # Run threads
        threads = []
        for _ in range(10):
            thread = threading.Thread(target=worker)
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        print(f"Thread results: {len(results)} successful, {len(errors)} errors")
        
        # Should complete without major errors
        assert len(results) >= 8, "Most threads should succeed"
        assert len(errors) <= 2, "Should have minimal thread errors"
    
    def test_profile_data_concurrent_access(self):
        """Test concurrent access to profile data"""
        import threading
        
        profiler = ProfileData()
        results = []
        
        def worker(worker_id):
            try:
                for i in range(100):
                    profiler.record_function_call(f"worker_{worker_id}_func_{i}")
                results.append(worker_id)
            except Exception as e:
                results.append(f"error_{worker_id}: {e}")
        
        # Run concurrent workers
        threads = []
        for i in range(5):
            thread = threading.Thread(target=worker, args=(i,))
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        print(f"Concurrent profiling results: {results}")
        
        # Check that most workers completed
        successful = [r for r in results if isinstance(r, int)]
        assert len(successful) >= 3, "Most workers should complete successfully"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])