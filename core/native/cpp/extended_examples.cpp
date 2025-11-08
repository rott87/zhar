#include "zhar_vm.h"
#include "zhar_bytecode.h" 
#include "zhar_types.h"
#include "zhar_object.h"
#include <iostream>
#include <iomanip>

using namespace zhar;

void test_additional_examples() {
    std::cout << "\n🧪 Допълнителни примери и демонстрации..." << std::endl;
    std::cout << std::string(50, '-') << std::endl;
    
    ZharVM vm;
    vm.set_debug_mode(false);
    
    // Example 1: Сложни аритметични изрази
    {
        std::cout << "📋 Пример 1: Математически израз (5 + 3) * 2 - 1" << std::endl;
        auto code = std::make_shared<Code>("math_expr");
        code->add_constant(5);
        code->add_constant(3);
        code->add_constant(2);
        code->add_constant(1);
        
        code->emit(OpCode::LOAD_CONST, 0);  // 5
        code->emit(OpCode::LOAD_CONST, 1);  // 3
        code->emit(OpCode::BINARY_ADD);     // 8
        code->emit(OpCode::LOAD_CONST, 2);  // 2
        code->emit(OpCode::BINARY_MUL);     // 16
        code->emit(OpCode::LOAD_CONST, 3);  // 1
        code->emit(OpCode::BINARY_SUB);     // 15
        code->emit(OpCode::RETURN);
        
        auto result = vm.run(code);
        std::cout << "   Резултат: " << std::get<ZharInt>(result) << std::endl;
    }
    
    // Example 2: Float точност
    {
        std::cout << "\n📋 Пример 2: Float точност 0.1 + 0.2" << std::endl;
        auto code = std::make_shared<Code>("float_precision");
        code->add_constant(0.1);
        code->add_constant(0.2);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::BINARY_ADD);
        code->emit(OpCode::RETURN);
        
        auto result = vm.run(code);
        std::cout << "   Резултат: " << std::get<ZharFloat>(result) << std::endl;
    }
    
    // Example 3: Кирилица в strings
    {
        std::cout << "\n📋 Пример 3: Кирилски текст 'България' + ' е красива!'" << std::endl;
        auto code = std::make_shared<Code>("cyrillic");
        code->add_constant(std::string("България"));
        code->add_constant(std::string(" е красива!"));
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::BINARY_ADD);
        code->emit(OpCode::RETURN);
        
        auto result = vm.run(code);
        std::cout << "   Резултат: \"" << std::get<std::string>(result) << "\"" << std::endl;
    }
    
    // Example 4: List операции
    {
        std::cout << "\n📋 Пример 4: Работа със списъци" << std::endl;
        auto list = std::make_shared<ZharList>();
        
        // Добавяне на элементи
        list->push_back(ZharValue(std::string("първи")));
        list->push_back(ZharValue(std::string("втори"))); 
        list->push_back(ZharValue(std::string("трети")));
        
        std::cout << "   Списък с " << list->size() << " елемента:" << std::endl;
        for (size_t i = 0; i < list->size(); i++) {
            auto item = list->at(i);
            std::cout << "   [" << i << "] = \"" 
                      << std::get<std::string>(item) << "\"" << std::endl;
        }
    }
    
    // Example 5: Dictionary за човек
    {
        std::cout << "\n📋 Пример 5: Речник с данни за човек" << std::endl;
        auto person = std::make_shared<ZharDict>();
        (*person)["име"] = ZharValue(std::string("Георги Иванов"));
        (*person)["възраст"] = ZharValue(25);
        (*person)["град"] = ZharValue(std::string("София"));
        (*person)["женен"] = ZharValue(false);
        (*person)["заплата"] = ZharValue(2500.50);
        
        std::cout << "   Данни за човека:" << std::endl;
        for (const auto& key : person->keys()) {
            auto value = person->at(key);
            std::cout << "   " << key << " = ";
            
            if (std::holds_alternative<std::string>(value)) {
                std::cout << "\"" << std::get<std::string>(value) << "\"";
            } else if (std::holds_alternative<ZharInt>(value)) {
                std::cout << std::get<ZharInt>(value);
            } else if (std::holds_alternative<ZharFloat>(value)) {
                std::cout << std::get<ZharFloat>(value);
            } else if (std::holds_alternative<ZharBool>(value)) {
                std::cout << (std::get<ZharBool>(value) ? "true" : "false");
            }
            std::cout << std::endl;
        }
    }
    
    // Example 6: Object модел - Студент
    {
        std::cout << "\n📋 Пример 6: Обект модел - Студент" << std::endl;
        auto student = std::make_shared<ZharObject>("Студент");
        student->set_attribute("име", ZharValue(std::string("Мария Петрова")));
        student->set_attribute("факултетен_номер", ZharValue(std::string("М12345")));
        student->set_attribute("курс", ZharValue(2));
        student->set_attribute("специалност", ZharValue(std::string("Информатика")));
        student->set_attribute("среден_успех", ZharValue(5.85));
        
        std::cout << "   Студент:" << std::endl;
        std::cout << "   - Име: \"" << std::get<std::string>(student->get_attribute("име")) << "\"" << std::endl;
        std::cout << "   - Номер: \"" << std::get<std::string>(student->get_attribute("факултетен_номер")) << "\"" << std::endl;
        std::cout << "   - Курс: " << std::get<ZharInt>(student->get_attribute("курс")) << std::endl;
        std::cout << "   - Специалност: \"" << std::get<std::string>(student->get_attribute("специалност")) << "\"" << std::endl;
        std::cout << "   - Среден успех: " << std::get<ZharFloat>(student->get_attribute("среден_успех")) << std::endl;
    }
    
    // Example 7: Nested структури
    {
        std::cout << "\n📋 Пример 7: Вложени структури - компания с отдели" << std::endl;
        
        // Създаване на служители
        auto emp1 = std::make_shared<ZharDict>();
        (*emp1)["име"] = ZharValue(std::string("Иван"));
        (*emp1)["позиция"] = ZharValue(std::string("Разработчик"));
        
        auto emp2 = std::make_shared<ZharDict>();  
        (*emp2)["име"] = ZharValue(std::string("Мария"));
        (*emp2)["позиция"] = ZharValue(std::string("Дизайнер"));
        
        // Списък със служители
        auto employees = std::make_shared<ZharList>();
        employees->push_back(ZharValue(emp1));
        employees->push_back(ZharValue(emp2));
        
        // Отдел
        auto department = std::make_shared<ZharDict>();
        (*department)["име"] = ZharValue(std::string("IT Отдел"));
        (*department)["служители"] = ZharValue(employees);
        (*department)["бюджет"] = ZharValue(50000.0);
        
        std::cout << "   Отдел: \"" << std::get<std::string>(department->at("име")) << "\"" << std::endl;
        std::cout << "   Бюджет: " << std::get<ZharFloat>(department->at("бюджет")) << " лв." << std::endl;
        
        auto emp_list = std::get<std::shared_ptr<ZharList>>(department->at("служители"));
        std::cout << "   Служители (" << emp_list->size() << "):" << std::endl;
        
        for (size_t i = 0; i < emp_list->size(); i++) {
            auto emp = std::get<std::shared_ptr<ZharDict>>(emp_list->at(i));
            std::cout << "   - " << std::get<std::string>(emp->at("име"))
                      << " (" << std::get<std::string>(emp->at("позиция")) << ")" << std::endl;
        }
    }
    
    // Example 8: Аритметика с променливи
    {
        std::cout << "\n📋 Пример 8: Променливи и аритметика x = 10, y = x * 2" << std::endl;
        auto code = std::make_shared<Code>("variables");
        code->add_constant(10);
        code->add_constant(2);
        code->add_name("x");
        code->add_name("y");
        
        // x = 10
        code->emit(OpCode::LOAD_CONST, 0);  // 10
        code->emit(OpCode::STORE_NAME, 0);  // x = 10
        
        // y = x * 2
        code->emit(OpCode::LOAD_NAME, 0);   // x
        code->emit(OpCode::LOAD_CONST, 1);  // 2
        code->emit(OpCode::BINARY_MUL);     // x * 2
        code->emit(OpCode::STORE_NAME, 1);  // y = x * 2
        
        // return y
        code->emit(OpCode::LOAD_NAME, 1);   // y
        code->emit(OpCode::RETURN);
        
        auto result = vm.run(code);
        std::cout << "   x = 10, y = x * 2 = " << std::get<ZharInt>(result) << std::endl;
    }
    
    // Example 9: Boolean логика
    {
        std::cout << "\n📋 Пример 9: Boolean сравнения и логика" << std::endl;
        
        // True == True
        auto code1 = std::make_shared<Code>("bool_eq");
        code1->add_constant(true);
        code1->add_constant(true);
        code1->emit(OpCode::LOAD_CONST, 0);
        code1->emit(OpCode::LOAD_CONST, 1);
        code1->emit(OpCode::COMPARE_OP, static_cast<int>(CompareOp::EQ));
        code1->emit(OpCode::RETURN);
        
        auto result1 = vm.run(code1);
        std::cout << "   true == true: " 
                  << (std::get<ZharBool>(result1) ? "true" : "false") << std::endl;
                  
        // 5 <= 10
        auto code2 = std::make_shared<Code>("less_eq");
        code2->add_constant(5);
        code2->add_constant(10);
        code2->emit(OpCode::LOAD_CONST, 0);
        code2->emit(OpCode::LOAD_CONST, 1);
        code2->emit(OpCode::COMPARE_OP, static_cast<int>(CompareOp::LE));
        code2->emit(OpCode::RETURN);
        
        auto result2 = vm.run(code2);
        std::cout << "   5 <= 10: " 
                  << (std::get<ZharBool>(result2) ? "true" : "false") << std::endl;
    }
    
    // Example 10: Stack манипулации
    {
        std::cout << "\n📋 Пример 10: Stack операции - DUP, POP, swap" << std::endl;
        auto code = std::make_shared<Code>("stack_demo");
        code->add_constant(100);
        code->add_constant(200);
        
        code->emit(OpCode::LOAD_CONST, 0);  // [100]
        code->emit(OpCode::LOAD_CONST, 1);  // [100, 200]
        code->emit(OpCode::DUP_TOP);        // [100, 200, 200]
        code->emit(OpCode::POP_TOP);        // [100, 200]
        code->emit(OpCode::BINARY_ADD);     // [300]
        code->emit(OpCode::RETURN);
        
        auto result = vm.run(code);
        std::cout << "   100 + 200 (чрез stack операции) = " 
                  << std::get<ZharInt>(result) << std::endl;
    }
    
    std::cout << "\n✨ Всички примери успешно демонстрираха Zhar C++ ядрото!" << std::endl;
}

int main() {
    try {
        test_additional_examples();
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }
}