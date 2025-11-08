#ifndef ZHAR_PYTHON_BRIDGE_H
#define ZHAR_PYTHON_BRIDGE_H

#include "zhar_types.h"
#include "zhar_bytecode.h"
#include "zhar_vm.h"
#include <memory>

// Forward declaration for Python interoperability
struct _object;
typedef _object PyObject;

namespace zhar {

// Bridge class for interfacing with Python
class PythonBridge {
private:
    bool python_initialized_;
    std::shared_ptr<ZharVM> vm_;
    
public:
    PythonBridge();
    ~PythonBridge();
    
    // Initialization
    bool initialize();
    void finalize();
    bool is_initialized() const { return python_initialized_; }
    
    // VM management
    void set_vm(std::shared_ptr<ZharVM> vm) { vm_ = vm; }
    std::shared_ptr<ZharVM> get_vm() const { return vm_; }
    
    // Python ↔ Zhar value conversion
    ZharValue python_to_zhar(PyObject* obj);
    PyObject* zhar_to_python(const ZharValue& value);
    
    // Code execution
    ZharValue execute_code(std::shared_ptr<Code> code);
    std::shared_ptr<Code> compile_source(const std::string& source);
    
    // Error handling
    void handle_python_error();
    PyObject* create_zhar_exception(const ZharError& error);
    
    // Module functions
    PyObject* create_python_module();
    void register_builtin_functions(PyObject* module);
};

// Global bridge instance
extern std::unique_ptr<PythonBridge> g_python_bridge;

// C API functions for Python extension
extern "C" {
    // Module initialization
    PyObject* PyInit_zhar_core();
    
    // VM functions
    PyObject* zhar_create_vm(PyObject* self, PyObject* args);
    PyObject* zhar_execute_code(PyObject* self, PyObject* args);
    PyObject* zhar_set_debug_mode(PyObject* self, PyObject* args);
    PyObject* zhar_set_trace_mode(PyObject* self, PyObject* args);
    
    // Code object functions
    PyObject* zhar_create_code(PyObject* self, PyObject* args);
    PyObject* zhar_disassemble_code(PyObject* self, PyObject* args);
    
    // Value conversion functions
    PyObject* zhar_to_py_value(PyObject* self, PyObject* args);
    PyObject* py_to_zhar_value(PyObject* self, PyObject* args);
    
    // Utility functions
    PyObject* zhar_get_version(PyObject* self, PyObject* args);
    PyObject* zhar_get_builtin_names(PyObject* self, PyObject* args);
}

} // namespace zhar

#endif // ZHAR_PYTHON_BRIDGE_H