# ЖАР C++ Core v2 - Python Bindings

## Преглед

Python може да говори с ЖАР C++ Core чрез:
1. **CFFI** върху C ABI (предпочитан, стабилен)
2. **pybind11** върху C++ API (само ако е нужно)

## Метод 1: CFFI (предпочитан)

### setup.py

```python
from setuptools import setup, Extension
from cffi import FFI

ffi = FFI()

# C declarations
ffi.cdef("""
    typedef struct ZharCompiler* ZharCompilerHandle;
    typedef struct ZharProgram* ZharProgramHandle;
    typedef struct ZharResult* ZharResultHandle;
    
    typedef struct {
        uint32_t code;
        uint32_t start_line;
        uint32_t start_col;
        uint32_t end_line;
        uint32_t end_col;
        const char* message;
        size_t note_count;
        const char** note_messages;
    } ZharError;
    
    typedef struct {
        int success;
        ZharProgramHandle program;
        ZharError error;
    } ZharResult;
    
    ZharCompilerHandle zhar_compiler_create(void);
    void zhar_compiler_destroy(ZharCompilerHandle compiler);
    ZharResultHandle zhar_compile(ZharCompilerHandle compiler, const char* source);
    void zhar_result_destroy(ZharResultHandle result);
    ZharResult zhar_result_get(ZharResultHandle result);
    void zhar_program_destroy(ZharProgramHandle program);
    int zhar_program_execute(ZharProgramHandle program);
    size_t zhar_v3_zir_serialize(ZharProgramHandle program, uint8_t* buffer, size_t buffer_size);
    const char* zhar_version(void);
""")

ffi.set_source("_zhar_core",
    """
    #include "ffi/c_abi.h"
    """,
    libraries=['zhar_cpp_core'],
    library_dirs=['/usr/local/lib'],
    include_dirs=['/usr/local/include']
)

if __name__ == "__main__":
    ffi.compile()
```

### zhar_core.py (Python wrapper)

```python
from _zhar_core import ffi, lib
from typing import Optional, List

class ZharError(Exception):
    def __init__(self, error):
        self.code = error.code
        self.start_line = error.start_line
        self.start_col = error.start_col
        self.end_line = error.end_line
        self.end_col = error.end_col
        self.message = ffi.string(error.message).decode('utf-8') if error.message else ""
        super().__init__(self.message)

class Compiler:
    def __init__(self):
        self.handle = lib.zhar_compiler_create()
        if not self.handle:
            raise RuntimeError("Failed to create compiler")
    
    def __del__(self):
        if self.handle:
            lib.zhar_compiler_destroy(self.handle)
    
    def compile(self, source: str) -> 'Program':
        source_bytes = source.encode('utf-8')
        result_handle = lib.zhar_compile(self.handle, source_bytes)
        
        if not result_handle:
            raise RuntimeError("Compilation failed")
        
        try:
            result = lib.zhar_result_get(result_handle)
            
            if result.success == 0:
                raise ZharError(result.error)
            
            return Program(result.program)
        finally:
            lib.zhar_result_destroy(result_handle)

class Program:
    def __init__(self, handle):
        self.handle = handle
    
    def __del__(self):
        if self.handle:
            lib.zhar_program_destroy(self.handle)
    
    def execute(self) -> None:
        result = lib.zhar_program_execute(self.handle)
        if result != 0:
            raise RuntimeError("Execution failed")
    
    def serialize(self) -> bytes:
        buffer_size = 1024 * 1024  # 1MB
        buffer = ffi.new(f"uint8_t[{buffer_size}]")
        size = lib.zhar_v3_zir_serialize(self.handle, buffer, buffer_size)
        
        if size == 0:
            raise RuntimeError("Serialization failed")
        
        return bytes(buffer[0:size])

def compile(source: str) -> Program:
    compiler = Compiler()
    return compiler.compile(source)

def version() -> str:
    return ffi.string(lib.zhar_version()).decode('utf-8')
```

### Примерна употреба

```python
import zhar_core

# Compile
source = """
нека x = 10
печат x
"""

try:
    program = zhar_core.compile(source)
    program.execute()
    
    # Serialize
    binary = program.serialize()
    print(f"Serialized size: {len(binary)} bytes")
    
except zhar_core.ZharError as e:
    print(f"Error: {e.message} at {e.start_line}:{e.start_col}")
```

## Метод 2: pybind11 (само ако е нужно)

### CMakeLists.txt

```cmake
find_package(pybind11 REQUIRED)

pybind11_add_module(zhar_python bindings/python/pybind11_bindings.cpp)

target_link_libraries(zhar_python PRIVATE
    zhar_cpp_core
    pybind11::module
)
```

### pybind11_bindings.cpp

```cpp
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include "ffi/cpp_api.h"

namespace py = pybind11;

PYBIND11_MODULE(zhar_python, m) {
    m.doc() = "ЖАР C++ Core v2 Python bindings";
    
    py::class_<zhar::Compiler>(m, "Compiler")
        .def(py::init<>())
        .def("compile", &zhar::Compiler::compile);
    
    py::class_<zhar::Program>(m, "Program")
        .def("execute", &zhar::Program::execute)
        .def("serialize_binary", &zhar::Program::serialize_binary);
    
    m.def("compile", &zhar::compile, "Compile source code");
    m.def("version", []() { return "2.0.0"; });
}
```

### Примерна употреба

```python
import zhar_python

compiler = zhar_python.Compiler()
result = compiler.compile("нека x = 10")

if result.has_value():
    program = result.value()
    program.execute()
else:
    error = result.error()
    print(f"Error: {error.message}")
```

## Инсталация

### CFFI метод

```bash
pip install cffi
python setup.py build_ext --inplace
```

### pybind11 метод

```bash
pip install pybind11
cmake .. -DZHAR_ENABLE_PYTHON_BINDINGS=ON
cmake --build .
```

## Препоръки

1. **Използвайте CFFI** за стабилност и простота
2. **pybind11** само ако имате нужда от C++ features
3. **Error handling** с Python exceptions
4. **Type hints** за по-добра DX

---

**Python Bindings** - Лесен интероп с ЖАР! 🐍

