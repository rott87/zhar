#include "zhar_python_bridge.h"
#include "zhar_object.h"
#include <Python.h>
#include <iostream>

namespace zhar {

// Global bridge instance
std::unique_ptr<PythonBridge> g_python_bridge = nullptr;

PythonBridge::PythonBridge() : python_initialized_(false) {
    vm_ = std::make_shared<ZharVM>();
}

PythonBridge::~PythonBridge() {
    finalize();
}

bool PythonBridge::initialize() {
    if (python_initialized_) {
        return true;
    }
    
    // Python should already be initialized by the interpreter
    if (!Py_IsInitialized()) {
        std::cerr << "Python not initialized!" << std::endl;
        return false;
    }
    
    python_initialized_ = true;
    
    // Setup built-in classes in VM
    auto& builtins = const_cast<std::unordered_map<std::string, ZharValue>&>(vm_->builtins());
    setup_builtin_classes(builtins);
    
    return true;
}

void PythonBridge::finalize() {
    python_initialized_ = false;
    vm_.reset();
}

ZharValue PythonBridge::python_to_zhar(PyObject* obj) {
    if (obj == nullptr || obj == Py_None) {
        return nullptr;
    }
    
    if (PyBool_Check(obj)) {
        return obj == Py_True;
    }
    
    if (PyLong_Check(obj)) {
        return static_cast<ZharInt>(PyLong_AsLongLong(obj));
    }
    
    if (PyFloat_Check(obj)) {
        return PyFloat_AsDouble(obj);
    }
    
    if (PyUnicode_Check(obj)) {
        const char* str = PyUnicode_AsUTF8(obj);
        return std::string(str ? str : "");
    }
    
    if (PyList_Check(obj)) {
        Py_ssize_t size = PyList_Size(obj);
        std::vector<ZharValue> items;
        
        for (Py_ssize_t i = 0; i < size; i++) {
            PyObject* item = PyList_GetItem(obj, i);
            items.push_back(python_to_zhar(item));
        }
        
        return create_zhar_list(items);
    }
    
    if (PyDict_Check(obj)) {
        std::unordered_map<std::string, ZharValue> items;
        
        PyObject* key;
        PyObject* value;
        Py_ssize_t pos = 0;
        
        while (PyDict_Next(obj, &pos, &key, &value)) {
            if (PyUnicode_Check(key)) {
                const char* key_str = PyUnicode_AsUTF8(key);
                if (key_str) {
                    items[std::string(key_str)] = python_to_zhar(value);
                }
            }
        }
        
        return create_zhar_dict(items);
    }
    
    // For unsupported types, convert to string representation
    PyObject* str_obj = PyObject_Str(obj);
    if (str_obj) {
        const char* str = PyUnicode_AsUTF8(str_obj);
        std::string result = str ? std::string(str) : "<неподдържан обект>";
        Py_DECREF(str_obj);
        return result;
    }
    
    return std::string("<неподдържан обект>");
}

PyObject* PythonBridge::zhar_to_python(const ZharValue& value) {
    return std::visit([&value](const auto& v) -> PyObject* {
        using T = std::decay_t<decltype(v)>;
        
        if constexpr (std::is_same_v<T, std::nullptr_t>) {
            Py_RETURN_NONE;
        } else if constexpr (std::is_same_v<T, ZharBool>) {
            return PyBool_FromLong(v ? 1 : 0);
        } else if constexpr (std::is_same_v<T, ZharInt>) {
            return PyLong_FromLongLong(v);
        } else if constexpr (std::is_same_v<T, ZharFloat>) {
            return PyFloat_FromDouble(v);
        } else if constexpr (std::is_same_v<T, ZharString>) {
            return PyUnicode_FromString(v.c_str());
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharList>>) {
            if (!v) {
                return PyList_New(0);
            }
            
            PyObject* list = PyList_New(v->size());
            for (size_t i = 0; i < v->size(); i++) {
                PyObject* item = g_python_bridge->zhar_to_python((*v)[i]);
                PyList_SetItem(list, i, item);
            }
            return list;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharDict>>) {
            if (!v) {
                return PyDict_New();
            }
            
            PyObject* dict = PyDict_New();
            for (const auto& pair : *v) {
                PyObject* key = PyUnicode_FromString(pair.first.c_str());
                PyObject* val = g_python_bridge->zhar_to_python(pair.second);
                PyDict_SetItem(dict, key, val);
                Py_DECREF(key);
                Py_DECREF(val);
            }
            return dict;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharObject>>) {
            if (!v) {
                Py_RETURN_NONE;
            }
            
            // Create a Python dict representing the object
            PyObject* dict = PyDict_New();
            
            // Add class name
            PyObject* class_name = PyUnicode_FromString(v->class_name().c_str());
            PyDict_SetItemString(dict, "__class__", class_name);
            Py_DECREF(class_name);
            
            // Add attributes
            auto attr_names = v->attribute_names();
            for (const auto& name : attr_names) {
                try {
                    ZharValue attr_value = v->get_attribute(name);
                    PyObject* py_value = g_python_bridge->zhar_to_python(attr_value);
                    PyDict_SetItemString(dict, name.c_str(), py_value);
                    Py_DECREF(py_value);
                } catch (const ZharError&) {
                    // Skip attributes that can't be accessed
                }
            }
            
            return dict;
        } else {
            // For functions, classes, and other complex types
            std::string str_repr = to_string(value);
            return PyUnicode_FromString(str_repr.c_str());
        }
    }, value);
}

ZharValue PythonBridge::execute_code(std::shared_ptr<Code> code) {
    if (!vm_) {
        throw ZharRuntimeError("VM not initialized");
    }
    
    return vm_->run(code);
}

std::shared_ptr<Code> PythonBridge::compile_source(const std::string& source) {
    // This is a placeholder - in practice, you'd call the Python parser/compiler
    // For now, create a simple code object that prints the source
    auto code = std::make_shared<Code>("<string>");
    
    // Add source as constant
    size_t const_idx = code->add_constant(source);
    
    // Create simple bytecode: LOAD_CONST, PRINT
    code->emit(OpCode::LOAD_CONST, const_idx);
    code->emit(OpCode::PRINT);
    code->emit(OpCode::RETURN);
    
    return code;
}

void PythonBridge::handle_python_error() {
    if (PyErr_Occurred()) {
        PyObject* ptype;
        PyObject* pvalue;
        PyObject* ptraceback;
        
        PyErr_Fetch(&ptype, &pvalue, &ptraceback);
        PyErr_NormalizeException(&ptype, &pvalue, &ptraceback);
        
        std::string error_msg = "Python error";
        
        if (pvalue) {
            PyObject* str_obj = PyObject_Str(pvalue);
            if (str_obj) {
                const char* error_str = PyUnicode_AsUTF8(str_obj);
                if (error_str) {
                    error_msg = std::string(error_str);
                }
                Py_DECREF(str_obj);
            }
        }
        
        Py_XDECREF(ptype);
        Py_XDECREF(pvalue);
        Py_XDECREF(ptraceback);
        
        throw ZharRuntimeError("Python error: " + error_msg);
    }
}

PyObject* PythonBridge::create_zhar_exception(const ZharError& error) {
    // Create a Python exception object from Zhar error
    PyObject* exception_dict = PyDict_New();
    
    PyDict_SetItemString(exception_dict, "type", PyUnicode_FromString(error.type().c_str()));
    PyDict_SetItemString(exception_dict, "message", PyUnicode_FromString(error.message().c_str()));
    
    // Add stack trace
    PyObject* stack_list = PyList_New(error.stack_trace().size());
    for (size_t i = 0; i < error.stack_trace().size(); i++) {
        PyObject* frame = PyUnicode_FromString(error.stack_trace()[i].c_str());
        PyList_SetItem(stack_list, i, frame);
    }
    PyDict_SetItemString(exception_dict, "stack_trace", stack_list);
    Py_DECREF(stack_list);
    
    return exception_dict;
}

} // namespace zhar

// C API implementations
extern "C" {

static PyMethodDef zhar_methods[] = {
    {"create_vm", zhar::zhar_create_vm, METH_NOARGS, "Create a new Zhar VM instance"},
    {"execute_code", zhar::zhar_execute_code, METH_VARARGS, "Execute Zhar bytecode"},
    {"set_debug_mode", zhar::zhar_set_debug_mode, METH_VARARGS, "Set VM debug mode"},
    {"set_trace_mode", zhar::zhar_set_trace_mode, METH_VARARGS, "Set VM trace mode"},
    {"create_code", zhar::zhar_create_code, METH_VARARGS, "Create Code object"},
    {"disassemble_code", zhar::zhar_disassemble_code, METH_VARARGS, "Disassemble Code object"},
    {"get_version", zhar::zhar_get_version, METH_NOARGS, "Get Zhar version"},
    {"get_builtin_names", zhar::zhar_get_builtin_names, METH_NOARGS, "Get builtin function names"},
    {nullptr, nullptr, 0, nullptr}
};

static PyModuleDef zhar_module = {
    PyModuleDef_HEAD_INIT,
    "zhar_core",
    "Zhar programming language C++ core",
    -1,
    zhar_methods
};

} // extern "C"

// Module initialization function (must be extern "C")
extern "C" PyObject* PyInit_zhar_core() {
    PyObject* module = PyModule_Create(&zhar_module);
    if (!module) {
        return nullptr;
    }
    
    // Initialize the bridge
    if (!zhar::g_python_bridge) {
        zhar::g_python_bridge = std::make_unique<zhar::PythonBridge>();
    }
    
    if (!zhar::g_python_bridge->initialize()) {
        Py_DECREF(module);
        PyErr_SetString(PyExc_RuntimeError, "Failed to initialize Zhar bridge");
        return nullptr;
    }
    
    return module;
}

} // extern "C"

// C API function implementations (outside extern "C")
namespace zhar {

PyObject* zhar_create_vm(PyObject* self, PyObject* args) {
    try {
        if (!g_python_bridge) {
            PyErr_SetString(PyExc_RuntimeError, "Zhar bridge not initialized");
            return nullptr;
        }
        
        // VM is already created in the bridge, just return success
        Py_RETURN_TRUE;
        
    } catch (const std::exception& e) {
        PyErr_SetString(PyExc_RuntimeError, e.what());
        return nullptr;
    }
}

PyObject* zhar_execute_code(PyObject* self, PyObject* args) {
    PyObject* py_constants;
    PyObject* py_names;
    PyObject* py_instructions;
    
    if (!PyArg_ParseTuple(args, "OOO", &py_constants, &py_names, &py_instructions)) {
        return nullptr;
    }
    
    try {
        if (!g_python_bridge) {
            PyErr_SetString(PyExc_RuntimeError, "Zhar bridge not initialized");
            return nullptr;
        }
        
        // Create Code object from Python data
        auto code = std::make_shared<Code>();
        
        // Convert constants
        if (PyList_Check(py_constants)) {
            Py_ssize_t size = PyList_Size(py_constants);
            for (Py_ssize_t i = 0; i < size; i++) {
                PyObject* item = PyList_GetItem(py_constants, i);
                ZharValue value = g_python_bridge->python_to_zhar(item);
                code->add_constant(value);
            }
        }
        
        // Convert names
        if (PyList_Check(py_names)) {
            Py_ssize_t size = PyList_Size(py_names);
            for (Py_ssize_t i = 0; i < size; i++) {
                PyObject* item = PyList_GetItem(py_names, i);
                if (PyUnicode_Check(item)) {
                    const char* name = PyUnicode_AsUTF8(item);
                    if (name) {
                        code->add_name(std::string(name));
                    }
                }
            }
        }
        
        // Convert instructions
        if (PyList_Check(py_instructions)) {
            Py_ssize_t size = PyList_Size(py_instructions);
            for (Py_ssize_t i = 0; i < size; i++) {
                PyObject* instr = PyList_GetItem(py_instructions, i);
                if (PyTuple_Check(instr) && PyTuple_Size(instr) >= 1) {
                    PyObject* op_name = PyTuple_GetItem(instr, 0);
                    if (PyUnicode_Check(op_name)) {
                        const char* op_str = PyUnicode_AsUTF8(op_name);
                        if (op_str) {
                            // Map string to OpCode enum
                            OpCode op = OpCode::NOP; // default
                            if (strcmp(op_str, "LOAD_CONST") == 0) op = OpCode::LOAD_CONST;
                            else if (strcmp(op_str, "LOAD_NAME") == 0) op = OpCode::LOAD_NAME;
                            else if (strcmp(op_str, "STORE_NAME") == 0) op = OpCode::STORE_NAME;
                            else if (strcmp(op_str, "PRINT") == 0) op = OpCode::PRINT;
                            else if (strcmp(op_str, "RETURN") == 0) op = OpCode::RETURN;
                            else if (strcmp(op_str, "BINARY_ADD") == 0) op = OpCode::BINARY_ADD;
                            else if (strcmp(op_str, "BINARY_SUB") == 0) op = OpCode::BINARY_SUB;
                            else if (strcmp(op_str, "BINARY_MUL") == 0) op = OpCode::BINARY_MUL;
                            else if (strcmp(op_str, "BINARY_DIV") == 0) op = OpCode::BINARY_DIV;
                            else if (strcmp(op_str, "CALL") == 0) op = OpCode::CALL;
                            
                            if (PyTuple_Size(instr) >= 2) {
                                PyObject* arg = PyTuple_GetItem(instr, 1);
                                if (PyLong_Check(arg)) {
                                    int32_t arg_val = PyLong_AsLong(arg);
                                    code->emit(op, arg_val);
                                } else {
                                    code->emit(op);
                                }
                            } else {
                                code->emit(op);
                            }
                        }
                    }
                }
            }
        }
        
        // Execute the code
        ZharValue result = g_python_bridge->execute_code(code);
        
        // Convert result back to Python
        return g_python_bridge->zhar_to_python(result);
        
    } catch (const ZharError& e) {
        PyObject* zhar_exception = g_python_bridge->create_zhar_exception(e);
        PyErr_SetObject(PyExc_RuntimeError, zhar_exception);
        Py_DECREF(zhar_exception);
        return nullptr;
    } catch (const std::exception& e) {
        PyErr_SetString(PyExc_RuntimeError, e.what());
        return nullptr;
    }
}

PyObject* zhar_set_debug_mode(PyObject* self, PyObject* args) {
    int enabled;
    if (!PyArg_ParseTuple(args, "p", &enabled)) {
        return nullptr;
    }
    
    try {
        if (!g_python_bridge || !g_python_bridge->get_vm()) {
            PyErr_SetString(PyExc_RuntimeError, "VM not initialized");
            return nullptr;
        }
        
        g_python_bridge->get_vm()->set_debug_mode(enabled != 0);
        Py_RETURN_NONE;
        
    } catch (const std::exception& e) {
        PyErr_SetString(PyExc_RuntimeError, e.what());
        return nullptr;
    }
}

PyObject* zhar_set_trace_mode(PyObject* self, PyObject* args) {
    int enabled;
    if (!PyArg_ParseTuple(args, "p", &enabled)) {
        return nullptr;
    }
    
    try {
        if (!g_python_bridge || !g_python_bridge->get_vm()) {
            PyErr_SetString(PyExc_RuntimeError, "VM not initialized");
            return nullptr;
        }
        
        g_python_bridge->get_vm()->set_trace_enabled(enabled != 0);
        Py_RETURN_NONE;
        
    } catch (const std::exception& e) {
        PyErr_SetString(PyExc_RuntimeError, e.what());
        return nullptr;
    }
}

PyObject* zhar_create_code(PyObject* self, PyObject* args) {
    // Implementation for creating Code objects from Python
    PyErr_SetString(PyExc_NotImplementedError, "create_code not yet implemented");
    return nullptr;
}

PyObject* zhar_disassemble_code(PyObject* self, PyObject* args) {
    // Implementation for disassembling Code objects
    PyErr_SetString(PyExc_NotImplementedError, "disassemble_code not yet implemented");
    return nullptr;
}

PyObject* zhar_get_version(PyObject* self, PyObject* args) {
    return PyUnicode_FromString("2.0.0-cpp");
}

PyObject* zhar_get_builtin_names(PyObject* self, PyObject* args) {
    try {
        if (!g_python_bridge || !g_python_bridge->get_vm()) {
            PyErr_SetString(PyExc_RuntimeError, "VM not initialized");
            return nullptr;
        }
        
        const auto& builtins = g_python_bridge->get_vm()->builtins();
        
        PyObject* list = PyList_New(builtins.size());
        size_t i = 0;
        for (const auto& pair : builtins) {
            PyObject* name = PyUnicode_FromString(pair.first.c_str());
            PyList_SetItem(list, i++, name);
        }
        
        return list;
        
    } catch (const std::exception& e) {
        PyErr_SetString(PyExc_RuntimeError, e.what());
        return nullptr;
    }
}

} // namespace zhar