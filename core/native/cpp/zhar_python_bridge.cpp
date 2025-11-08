#include "zhar_python_bridge.h"
#include "zhar_vm.h"
#include "zhar_bytecode.h"
#include <iostream>
#include <sstream>

namespace zhar {

// Global bridge instance
std::unique_ptr<PythonBridge> g_python_bridge = nullptr;

// PythonBridge implementation
bool PythonBridge::initialize() {
    vm_ = std::make_unique<ZharVM>();
    return true;
}

std::string PythonBridge::to_string(const ZharValue& value) {
    return std::visit([](const auto& v) -> std::string {
        using T = std::decay_t<decltype(v)>;
        
        if constexpr (std::is_same_v<T, std::nullptr_t>) {
            return "нил";
        } else if constexpr (std::is_same_v<T, ZharBool>) {
            return v ? "вярно" : "невярно";
        } else if constexpr (std::is_same_v<T, ZharInt>) {
            return std::to_string(v);
        } else if constexpr (std::is_same_v<T, ZharFloat>) {
            std::ostringstream oss;
            oss << v;
            return oss.str();
        } else if constexpr (std::is_same_v<T, std::string>) {
            return v;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharList>>) {
            std::string result = "[";
            for (size_t i = 0; i < v->items.size(); ++i) {
                if (i > 0) result += ", ";
                result += to_string(v->items[i]);
            }
            result += "]";
            return result;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharDict>>) {
            std::string result = "{";
            bool first = true;
            for (const auto& [key, value] : v->items) {
                if (!first) result += ", ";
                result += "\"" + key + "\": " + to_string(value);
                first = false;
            }
            result += "}";
            return result;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharObject>>) {
            return "<" + v->get_class_name() + " object>";
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharFunction>>) {
            return "<функция " + v->name + ">";
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharClass>>) {
            return "<клас " + v->name + ">";
        }
        
        return "<неподдържан обект>";
    }, value);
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
        } else if constexpr (std::is_same_v<T, std::string>) {
            return PyUnicode_FromString(v.c_str());
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharList>>) {
            PyObject* list = PyList_New(v->items.size());
            for (size_t i = 0; i < v->items.size(); ++i) {
                PyList_SetItem(list, i, zhar_to_python(v->items[i]));
            }
            return list;
        } else if constexpr (std::is_same_v<T, std::shared_ptr<ZharDict>>) {
            PyObject* dict = PyDict_New();
            for (const auto& [key, val] : v->items) {
                PyObject* py_key = PyUnicode_FromString(key.c_str());
                PyObject* py_val = zhar_to_python(val);
                PyDict_SetItem(dict, py_key, py_val);
                Py_DECREF(py_key);
                Py_DECREF(py_val);
            }
            return dict;
        } else {
            // For functions, classes, and other complex types
            std::string str_repr = to_string(value);
            return PyUnicode_FromString(str_repr.c_str());
        }
    }, value);
}

ZharValue PythonBridge::python_to_zhar(PyObject* obj) {
    if (obj == Py_None) {
        return nullptr;
    } else if (PyBool_Check(obj)) {
        return obj == Py_True;
    } else if (PyLong_Check(obj)) {
        return PyLong_AsLongLong(obj);
    } else if (PyFloat_Check(obj)) {
        return PyFloat_AsDouble(obj);
    } else if (PyUnicode_Check(obj)) {
        const char* str = PyUnicode_AsUTF8(obj);
        return std::string(str);
    } else if (PyList_Check(obj)) {
        auto list = std::make_shared<ZharList>();
        Py_ssize_t size = PyList_Size(obj);
        for (Py_ssize_t i = 0; i < size; ++i) {
            PyObject* item = PyList_GetItem(obj, i);
            list->items.push_back(python_to_zhar(item));
        }
        return list;
    } else if (PyDict_Check(obj)) {
        auto dict = std::make_shared<ZharDict>();
        PyObject* key, * value;
        Py_ssize_t pos = 0;
        while (PyDict_Next(obj, &pos, &key, &value)) {
            if (PyUnicode_Check(key)) {
                const char* key_str = PyUnicode_AsUTF8(key);
                dict->items[key_str] = python_to_zhar(value);
            }
        }
        return dict;
    } else {
        // Convert to string representation
        PyObject* str_obj = PyObject_Str(obj);
        const char* str = PyUnicode_AsUTF8(str_obj);
        std::string result(str);
        Py_DECREF(str_obj);
        return result;
    }
}

ZharValue PythonBridge::execute_code(std::shared_ptr<Code> code) {
    if (!vm_) {
        throw ZharRuntimeError("VM not initialized");
    }
    
    return vm_->run(code);
}

PyObject* PythonBridge::create_exception_dict(const ZharException& exc) {
    PyObject* exception_dict = PyDict_New();
    
    // Exception type and message
    PyDict_SetItemString(exception_dict, "type", PyUnicode_FromString(exc.get_type().c_str()));
    PyDict_SetItemString(exception_dict, "message", PyUnicode_FromString(exc.what()));
    
    // Stack trace
    PyObject* stack_list = PyList_New(exc.stack_trace.size());
    for (size_t i = 0; i < exc.stack_trace.size(); ++i) {
        const auto& frame = exc.stack_trace[i];
        PyObject* frame_dict = PyDict_New();
        
        PyDict_SetItemString(frame_dict, "function", PyUnicode_FromString(frame.function.c_str()));
        PyDict_SetItemString(frame_dict, "file", PyUnicode_FromString(frame.file.c_str()));
        PyDict_SetItemString(frame_dict, "line", PyLong_FromLongLong(frame.line));
        
        PyList_SetItem(stack_list, i, frame_dict);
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
    zhar_methods,
    nullptr,  // m_slots
    nullptr,  // m_traverse  
    nullptr,  // m_clear
    nullptr   // m_free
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

// C API function implementations
namespace zhar {

PyObject* zhar_create_vm(PyObject* self, PyObject* args) {
    (void)self; (void)args; // Suppress warnings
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
    (void)self; // Suppress warnings
    try {
        if (!g_python_bridge) {
            PyErr_SetString(PyExc_RuntimeError, "Zhar bridge not initialized");
            return nullptr;
        }
        
        PyObject* instructions_list;
        PyObject* constants_list;
        PyObject* names_list;
        const char* name = "unknown";
        
        if (!PyArg_ParseTuple(args, "OOO|s", &instructions_list, &constants_list, &names_list, &name)) {
            return nullptr;
        }
        
        // Create Code object from Python data
        auto code = std::make_shared<Code>(name);
        
        // Convert instructions
        Py_ssize_t inst_size = PyList_Size(instructions_list);
        for (Py_ssize_t i = 0; i < inst_size; ++i) {
            PyObject* inst_tuple = PyList_GetItem(instructions_list, i);
            if (PyTuple_Size(inst_tuple) >= 2) {
                PyObject* opcode_obj = PyTuple_GetItem(inst_tuple, 0);
                PyObject* arg_obj = PyTuple_GetItem(inst_tuple, 1);
                
                const char* opcode_str = PyUnicode_AsUTF8(opcode_obj);
                int arg = PyLong_AsLong(arg_obj);
                
                // Convert string to OpCode enum
                OpCode opcode = OpCode::NOP;
                if (std::string(opcode_str) == "LOAD_CONST") opcode = OpCode::LOAD_CONST;
                else if (std::string(opcode_str) == "BINARY_ADD") opcode = OpCode::BINARY_ADD;
                else if (std::string(opcode_str) == "BINARY_MUL") opcode = OpCode::BINARY_MUL;
                else if (std::string(opcode_str) == "PRINT") opcode = OpCode::PRINT;
                else if (std::string(opcode_str) == "RETURN") opcode = OpCode::RETURN;
                
                code->add_instruction(opcode, arg);
            }
        }
        
        // Convert constants
        Py_ssize_t const_size = PyList_Size(constants_list);
        for (Py_ssize_t i = 0; i < const_size; ++i) {
            PyObject* const_obj = PyList_GetItem(constants_list, i);
            ZharValue value = g_python_bridge->python_to_zhar(const_obj);
            code->add_constant(value);
        }
        
        // Convert names  
        Py_ssize_t names_size = PyList_Size(names_list);
        for (Py_ssize_t i = 0; i < names_size; ++i) {
            PyObject* name_obj = PyList_GetItem(names_list, i);
            const char* name_str = PyUnicode_AsUTF8(name_obj);
            code->add_name(name_str);
        }
        
        // Execute the code
        ZharValue result = g_python_bridge->execute_code(code);
        
        return g_python_bridge->zhar_to_python(result);
        
    } catch (const ZharException& e) {
        PyObject* exc_dict = g_python_bridge->create_exception_dict(e);
        PyErr_SetObject(PyExc_RuntimeError, exc_dict);
        Py_DECREF(exc_dict);
        return nullptr;
    } catch (const std::exception& e) {
        PyErr_SetString(PyExc_RuntimeError, e.what());
        return nullptr;
    }
}

PyObject* zhar_set_debug_mode(PyObject* self, PyObject* args) {
    (void)self; // Suppress warnings
    try {
        if (!g_python_bridge) {
            PyErr_SetString(PyExc_RuntimeError, "Zhar bridge not initialized");
            return nullptr;
        }
        
        int debug_mode;
        if (!PyArg_ParseTuple(args, "i", &debug_mode)) {
            return nullptr;
        }
        
        g_python_bridge->vm_->set_debug_mode(debug_mode != 0);
        Py_RETURN_NONE;
        
    } catch (const std::exception& e) {
        PyErr_SetString(PyExc_RuntimeError, e.what());
        return nullptr;
    }
}

PyObject* zhar_set_trace_mode(PyObject* self, PyObject* args) {
    (void)self; // Suppress warnings
    try {
        if (!g_python_bridge) {
            PyErr_SetString(PyExc_RuntimeError, "Zhar bridge not initialized");
            return nullptr;
        }
        
        int trace_mode;
        if (!PyArg_ParseTuple(args, "i", &trace_mode)) {
            return nullptr;
        }
        
        g_python_bridge->vm_->set_trace_mode(trace_mode != 0);
        Py_RETURN_NONE;
        
    } catch (const std::exception& e) {
        PyErr_SetString(PyExc_RuntimeError, e.what());
        return nullptr;
    }
}

PyObject* zhar_create_code(PyObject* self, PyObject* args) {
    (void)self; (void)args; // Suppress warnings
    // Placeholder implementation
    Py_RETURN_NONE;
}

PyObject* zhar_disassemble_code(PyObject* self, PyObject* args) {
    (void)self; (void)args; // Suppress warnings
    // Placeholder implementation
    Py_RETURN_NONE;
}

PyObject* zhar_get_version(PyObject* self, PyObject* args) {
    (void)self; (void)args; // Suppress warnings
    return PyUnicode_FromString("1.9.3-cpp");
}

PyObject* zhar_get_builtin_names(PyObject* self, PyObject* args) {
    (void)self; (void)args; // Suppress warnings
    try {
        if (!g_python_bridge) {
            PyErr_SetString(PyExc_RuntimeError, "Zhar bridge not initialized");
            return nullptr;
        }
        
        std::vector<std::string> builtin_names = {
            "печат", "len", "int", "float", "str", "bool",
            "Човек", "Точка", "list", "dict"
        };
        
        PyObject* list = PyList_New(builtin_names.size());
        size_t i = 0;
        for (const auto& name : builtin_names) {
            PyObject* name_obj = PyUnicode_FromString(name.c_str());
            PyList_SetItem(list, i++, name_obj);
        }
        
        return list;
        
    } catch (const std::exception& e) {
        PyErr_SetString(PyExc_RuntimeError, e.what());
        return nullptr;
    }
}

} // namespace zhar