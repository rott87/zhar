#include "zhar_vm.h"
#include "zhar_bytecode.h"
#include "zhar_object.h"
#include <iostream>

#ifdef STANDALONE_BUILD
// Standalone test main without Python dependencies

int main() {
    std::cout << "=== Zhar C++ Core Test ===" << std::endl;
    
    try {
        // Create VM
        auto vm = std::make_shared<zhar::ZharVM>();
        vm->set_debug_mode(true);
        vm->set_trace_enabled(true);
        
        std::cout << "VM created successfully" << std::endl;
        
        // Test basic math operations
        std::cout << "\n--- Testing Basic Math ---" << std::endl;
        
        auto code = std::make_shared<zhar::Code>("test_math");
        
        // Create bytecode for: 5 + 3 * 2
        size_t const_5 = code->add_constant(zhar::ZharInt(5));
        size_t const_3 = code->add_constant(zhar::ZharInt(3));
        size_t const_2 = code->add_constant(zhar::ZharInt(2));
        
        // Load 3, load 2, multiply
        code->emit(zhar::OpCode::LOAD_CONST, const_3);
        code->emit(zhar::OpCode::LOAD_CONST, const_2);
        code->emit(zhar::OpCode::BINARY_MUL);
        
        // Load 5, add
        code->emit(zhar::OpCode::LOAD_CONST, const_5);
        code->emit(zhar::OpCode::BINARY_ADD);
        
        // Print result
        code->emit(zhar::OpCode::PRINT);
        code->emit(zhar::OpCode::RETURN);
        
        std::cout << "Bytecode created, disassembling:" << std::endl;
        code->print_disassembly();
        
        std::cout << "\nExecuting..." << std::endl;
        auto result = vm->run(code);
        
        std::cout << "Result: " << zhar::to_string(result) << std::endl;
        
        // Test string operations
        std::cout << "\n--- Testing String Operations ---" << std::endl;
        
        auto string_code = std::make_shared<zhar::Code>("test_string");
        
        size_t hello_const = string_code->add_constant(std::string("Здравей "));
        size_t world_const = string_code->add_constant(std::string("свят!"));
        
        string_code->emit(zhar::OpCode::LOAD_CONST, hello_const);
        string_code->emit(zhar::OpCode::LOAD_CONST, world_const);
        string_code->emit(zhar::OpCode::BINARY_ADD);
        string_code->emit(zhar::OpCode::PRINT);
        string_code->emit(zhar::OpCode::RETURN);
        
        std::cout << "Executing string concatenation..." << std::endl;
        auto string_result = vm->run(string_code);
        
        // Test built-in objects
        std::cout << "\n--- Testing Built-in Objects ---" << std::endl;
        
        // Create a person object
        auto person_class = zhar::create_person_class();
        auto constructor = person_class->get_method("нов");
        auto person_func = std::get<std::shared_ptr<zhar::ZharFunction>>(constructor);
        
        std::vector<zhar::ZharValue> args = {
            std::string("Георги"),
            zhar::ZharInt(25)
        };
        
        auto person = person_func->call_native(args);
        
        std::cout << "Person created: " << zhar::to_string(person) << std::endl;
        
        // Test person method
        if (std::holds_alternative<std::shared_ptr<zhar::ZharObject>>(person)) {
            auto person_obj = std::get<std::shared_ptr<zhar::ZharObject>>(person);
            try {
                auto intro_method = person_class->get_method("представи_се");
                auto intro_func = std::get<std::shared_ptr<zhar::ZharFunction>>(intro_method);
                intro_func->call_native({person});
            } catch (const zhar::ZharError& e) {
                std::cout << "Error calling method: " << e.what() << std::endl;
            }
        }
        
        // Test lists and dictionaries
        std::cout << "\n--- Testing Collections ---" << std::endl;
        
        std::vector<zhar::ZharValue> list_items = {
            zhar::ZharInt(1),
            zhar::ZharInt(2), 
            zhar::ZharInt(3),
            std::string("четири")
        };
        
        auto test_list = zhar::create_zhar_list(list_items);
        std::cout << "List: " << zhar::to_string(test_list) << std::endl;
        
        std::unordered_map<std::string, zhar::ZharValue> dict_items = {
            {"име", std::string("Zhar")},
            {"версия", zhar::ZharFloat(2.0)},
            {"език", std::string("български")}
        };
        
        auto test_dict = zhar::create_zhar_dict(dict_items);
        std::cout << "Dict: " << zhar::to_string(test_dict) << std::endl;
        
        std::cout << "\n=== All tests completed successfully! ===" << std::endl;
        
    } catch (const zhar::ZharError& e) {
        std::cerr << "Zhar Error: " << e.what() << std::endl;
        std::cerr << "Type: " << e.type() << std::endl;
        
        if (!e.stack_trace().empty()) {
            std::cerr << "Stack trace:" << std::endl;
            for (const auto& frame : e.stack_trace()) {
                std::cerr << "  " << frame << std::endl;
            }
        }
        return 1;
        
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}

#else
// Python extension entry point
#include "zhar_python_bridge.h"

// This will be called when the Python module is imported
// The actual entry point is in zhar_python_bridge.cpp (PyInit_zhar_core)

#endif