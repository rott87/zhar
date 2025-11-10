"""
Real benchmarks comparing ЖАР against Python/Ruby/Lua.

Typical tasks: strings, lists, JSON, math, I/O.
"""
import json
import time
import subprocess
import sys
from pathlib import Path


class ComparisonBenchmark:
    """Benchmarks comparing ЖАР against Python/Ruby/Lua."""
    
    def __init__(self):
        self.results = {}
    
    def benchmark_strings(self):
        """Benchmark string operations."""
        results = {}
        
        # ЖАР
        zhar_code = """
        нека текст = "Hello, World!"
        нека главни = текст.upper()
        нека малки = текст.lower()
        нека дължина = len(текст)
        """
        zhar_time = self._benchmark_zhar(zhar_code)
        results['zhar'] = zhar_time
        
        # Python
        python_code = """
text = "Hello, World!"
upper = text.upper()
lower = text.lower()
length = len(text)
"""
        python_time = self._benchmark_python(python_code)
        results['python'] = python_time
        
        # Ruby
        ruby_code = """
text = "Hello, World!"
upper = text.upcase
lower = text.downcase
length = text.length
"""
        ruby_time = self._benchmark_ruby(ruby_code)
        results['ruby'] = ruby_time
        
        # Lua
        lua_code = """
text = "Hello, World!"
upper = string.upper(text)
lower = string.lower(text)
length = string.len(text)
"""
        lua_time = self._benchmark_lua(lua_code)
        results['lua'] = lua_time
        
        return results
    
    def benchmark_lists(self):
        """Benchmark list operations."""
        results = {}
        
        # ЖАР
        zhar_code = """
        нека списък = [1, 2, 3, 4, 5]
        нека сума = 0
        за елемент в списък
            нека сума = сума + елемент
        край
        """
        zhar_time = self._benchmark_zhar(zhar_code)
        results['zhar'] = zhar_time
        
        # Python
        python_code = """
lst = [1, 2, 3, 4, 5]
total = 0
for item in lst:
    total += item
"""
        python_time = self._benchmark_python(python_code)
        results['python'] = python_time
        
        # Ruby
        ruby_code = """
list = [1, 2, 3, 4, 5]
total = 0
list.each { |item| total += item }
"""
        ruby_time = self._benchmark_ruby(ruby_code)
        results['ruby'] = ruby_time
        
        # Lua
        lua_code = """
list = {1, 2, 3, 4, 5}
total = 0
for _, item in ipairs(list) do
    total = total + item
end
"""
        lua_time = self._benchmark_lua(lua_code)
        results['lua'] = lua_time
        
        return results
    
    def benchmark_json(self):
        """Benchmark JSON operations."""
        results = {}
        
        # ЖАР
        zhar_code = """
        нека данни = {"name": "ЖАР", "version": "2.1.0"}
        нека json = json.dumps(данни)
        нека парсиран = json.loads(json)
        """
        zhar_time = self._benchmark_zhar(zhar_code)
        results['zhar'] = zhar_time
        
        # Python
        python_code = """
import json
data = {"name": "ЖАР", "version": "2.1.0"}
json_str = json.dumps(data)
parsed = json.loads(json_str)
"""
        python_time = self._benchmark_python(python_code)
        results['python'] = python_time
        
        # Ruby
        ruby_code = """
require 'json'
data = {"name" => "ЖАР", "version" => "2.1.0"}
json_str = data.to_json
parsed = JSON.parse(json_str)
"""
        ruby_time = self._benchmark_ruby(ruby_code)
        results['ruby'] = ruby_time
        
        # Lua (using cjson if available)
        lua_code = """
local cjson = require "cjson"
local data = {name = "ЖАР", version = "2.1.0"}
local json_str = cjson.encode(data)
local parsed = cjson.decode(json_str)
"""
        lua_time = self._benchmark_lua(lua_code)
        results['lua'] = lua_time
        
        return results
    
    def benchmark_math(self):
        """Benchmark math operations."""
        results = {}
        
        # ЖАР
        zhar_code = """
        нека сума = 0
        за i от 1 до 1000000
            нека сума = сума + i
        край
        """
        zhar_time = self._benchmark_zhar(zhar_code)
        results['zhar'] = zhar_time
        
        # Python
        python_code = """
total = 0
for i in range(1, 1000001):
    total += i
"""
        python_time = self._benchmark_python(python_code)
        results['python'] = python_time
        
        # Ruby
        ruby_code = """
total = 0
(1..1000000).each { |i| total += i }
"""
        ruby_time = self._benchmark_ruby(ruby_code)
        results['ruby'] = ruby_time
        
        # Lua
        lua_code = """
total = 0
for i = 1, 1000000 do
    total = total + i
end
"""
        lua_time = self._benchmark_lua(lua_code)
        results['lua'] = lua_time
        
        return results
    
    def benchmark_io(self):
        """Benchmark I/O operations."""
        results = {}
        
        # ЖАР
        zhar_code = """
        нека файл = open("test.txt", "w")
        файл.write("Hello, World!")
        файл.close()
        нека файл = open("test.txt", "r")
        нека съдържание = файл.read()
        файл.close()
        """
        zhar_time = self._benchmark_zhar(zhar_code)
        results['zhar'] = zhar_time
        
        # Python
        python_code = """
with open("test.txt", "w") as f:
    f.write("Hello, World!")
with open("test.txt", "r") as f:
    content = f.read()
"""
        python_time = self._benchmark_python(python_code)
        results['python'] = python_time
        
        # Ruby
        ruby_code = """
File.open("test.txt", "w") { |f| f.write("Hello, World!") }
content = File.read("test.txt")
"""
        ruby_time = self._benchmark_ruby(ruby_code)
        results['ruby'] = ruby_time
        
        # Lua
        lua_code = """
local file = io.open("test.txt", "w")
file:write("Hello, World!")
file:close()
local file = io.open("test.txt", "r")
local content = file:read("*all")
file:close()
"""
        lua_time = self._benchmark_lua(lua_code)
        results['lua'] = lua_time
        
        return results
    
    def _benchmark_zhar(self, code):
        """Benchmark ЖАР code."""
        try:
            import subprocess
            start = time.perf_counter()
            result = subprocess.run(
                ['python', 'cli/zhar.py', 'run', '-e', code],
                capture_output=True,
                timeout=10
            )
            end = time.perf_counter()
            return end - start if result.returncode == 0 else None
        except Exception:
            return None
    
    def _benchmark_python(self, code):
        """Benchmark Python code."""
        try:
            start = time.perf_counter()
            exec(code)
            end = time.perf_counter()
            return end - start
        except Exception:
            return None
    
    def _benchmark_ruby(self, code):
        """Benchmark Ruby code."""
        try:
            import subprocess
            start = time.perf_counter()
            result = subprocess.run(
                ['ruby', '-e', code],
                capture_output=True,
                timeout=10
            )
            end = time.perf_counter()
            return end - start if result.returncode == 0 else None
        except Exception:
            return None
    
    def _benchmark_lua(self, code):
        """Benchmark Lua code."""
        try:
            import subprocess
            start = time.perf_counter()
            result = subprocess.run(
                ['lua', '-e', code],
                capture_output=True,
                timeout=10
            )
            end = time.perf_counter()
            return end - start if result.returncode == 0 else None
        except Exception:
            return None
    
    def run_all(self):
        """Run all benchmarks."""
        print("🔬 Running comparison benchmarks...")
        
        results = {
            'strings': self.benchmark_strings(),
            'lists': self.benchmark_lists(),
            'json': self.benchmark_json(),
            'math': self.benchmark_math(),
            'io': self.benchmark_io(),
        }
        
        # Save results
        with open('comparison_benchmarks.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        # Print summary
        print("\n📊 Benchmark Results:")
        for task, task_results in results.items():
            print(f"\n{task.upper()}:")
            for lang, time_val in task_results.items():
                if time_val:
                    print(f"  {lang}: {time_val:.6f}s")
                else:
                    print(f"  {lang}: N/A")
        
        return results


if __name__ == '__main__':
    benchmark = ComparisonBenchmark()
    benchmark.run_all()

