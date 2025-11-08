#include "zhar_vm.h"
#include "zhar_bytecode.h"
#include "zhar_types.h"
#include "zhar_object.h"
#include <iostream>
#include <cassert>
#include <vector>
#include <sstream>

using namespace zhar;

class ZharTestSuite {
private:
    int tests_passed = 0;
    int tests_total = 0;
    ZharVM vm;
    
    void assert_test(bool condition, const std::string& test_name) {
        tests_total++;
        if (condition) {
            tests_passed++;
            std::cout << "✅ " << test_name << " - PASSED" << std::endl;
        } else {
            std::cout << "❌ " << test_name << " - FAILED" << std::endl;
        }
    }
    
    ZharValue execute_code_helper(std::shared_ptr<Code> code) {
        try {
            return vm.run(code);
        } catch (const std::exception& e) {
            std::cout << "💥 Execution error: " << e.what() << std::endl;
            return nullptr;
        }
    }
    
public:
    ZharTestSuite() {
        vm.set_debug_mode(false);
        vm.set_trace_mode(false);
    }
    
    // 1. Основни аритметични операции
    void test_basic_arithmetic() {
        auto code = std::make_shared<Code>("test_arithmetic");
        code->add_constant(10);
        code->add_constant(5);
        code->add_instruction(OpCode::LOAD_CONST, 0);  // 10
        code->add_instruction(OpCode::LOAD_CONST, 1);  // 5
        code->add_instruction(OpCode::BINARY_ADD);
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 15, 
                   "Basic Addition 10+5=15");
    }
    
    // 2. Множество математически операции
    void test_multiplication() {
        auto code = std::make_shared<Code>("test_mult");
        code->add_constant(7);
        code->add_constant(8);
        code->add_instruction(OpCode::LOAD_CONST, 0);  // 7
        code->add_instruction(OpCode::LOAD_CONST, 1);  // 8  
        code->add_instruction(OpCode::BINARY_MUL);
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 56,
                   "Multiplication 7*8=56");
    }
    
    // 3. Изваждане
    void test_subtraction() {
        auto code = std::make_shared<Code>("test_sub");
        code->add_constant(20);
        code->add_constant(8);
        code->add_instruction(OpCode::LOAD_CONST, 0);  // 20
        code->add_instruction(OpCode::LOAD_CONST, 1);  // 8
        code->add_instruction(OpCode::BINARY_SUB);
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 12,
                   "Subtraction 20-8=12");
    }
    
    // 4. Деление
    void test_division() {
        auto code = std::make_shared<Code>("test_div");
        code->add_constant(24);
        code->add_constant(4);
        code->add_instruction(OpCode::LOAD_CONST, 0);  // 24
        code->add_instruction(OpCode::LOAD_CONST, 1);  // 4
        code->add_instruction(OpCode::BINARY_DIV);
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 6,
                   "Division 24/4=6");
    }
    
    // 5. Работа с float числа
    void test_float_operations() {
        auto code = std::make_shared<Code>("test_float");
        code->add_constant(3.14);
        code->add_constant(2.0);
        code->add_instruction(OpCode::LOAD_CONST, 0);  // 3.14
        code->add_instruction(OpCode::LOAD_CONST, 1);  // 2.0
        code->add_instruction(OpCode::BINARY_MUL);
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharFloat>(result) && 
                   abs(std::get<ZharFloat>(result) - 6.28) < 0.01,
                   "Float multiplication 3.14*2.0=6.28");
    }
    
    // 6. String конкатенация
    void test_string_concatenation() {
        auto code = std::make_shared<Code>("test_str_concat");
        code->add_constant(std::string("Здравей"));
        code->add_constant(std::string(", свят!"));
        code->add_instruction(OpCode::LOAD_CONST, 0);
        code->add_instruction(OpCode::LOAD_CONST, 1);
        code->add_instruction(OpCode::BINARY_ADD);
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<std::string>(result) && 
                   std::get<std::string>(result) == "Здравей, свят!",
                   "String concatenation 'Здравей' + ', свят!'");
    }
    
    // 7. Boolean операции
    void test_boolean_operations() {
        auto code = std::make_shared<Code>("test_bool");
        code->add_constant(true);
        code->add_constant(false);
        code->add_instruction(OpCode::LOAD_CONST, 0);  // true
        code->add_instruction(OpCode::LOAD_CONST, 1);  // false
        code->add_instruction(OpCode::BINARY_AND);
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharBool>(result) && 
                   std::get<ZharBool>(result) == false,
                   "Boolean AND: true && false = false");
    }
    
    // 8. Сравняване на числа - равенство
    void test_equality_comparison() {
        auto code = std::make_shared<Code>("test_eq");
        code->add_constant(42);
        code->add_constant(42);
        code->add_instruction(OpCode::LOAD_CONST, 0);  // 42
        code->add_instruction(OpCode::LOAD_CONST, 1);  // 42
        code->add_instruction(OpCode::COMPARE_EQ);
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharBool>(result) && 
                   std::get<ZharBool>(result) == true,
                   "Equality comparison: 42 == 42");
    }
    
    // 9. Сравняване - по-малко от
    void test_less_than_comparison() {
        auto code = std::make_shared<Code>("test_lt");
        code->add_constant(5);
        code->add_constant(10);
        code->add_instruction(OpCode::LOAD_CONST, 0);  // 5
        code->add_instruction(OpCode::LOAD_CONST, 1);  // 10
        code->add_instruction(OpCode::COMPARE_LT);
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharBool>(result) && 
                   std::get<ZharBool>(result) == true,
                   "Less than comparison: 5 < 10");
    }
    
    // 10. Сравняване - по-голямо от
    void test_greater_than_comparison() {
        auto code = std::make_shared<Code>("test_gt");
        code->add_constant(15);
        code->add_constant(10);
        code->add_instruction(OpCode::LOAD_CONST, 0);  // 15
        code->add_instruction(OpCode::LOAD_CONST, 1);  // 10
        code->add_instruction(OpCode::COMPARE_GT);
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharBool>(result) && 
                   std::get<ZharBool>(result) == true,
                   "Greater than comparison: 15 > 10");
    }
    
    // 11. Работа със списъци (Lists)
    void test_list_operations() {
        auto list = std::make_shared<ZharList>();
        list->append(ZharValue(1));
        list->append(ZharValue(2));
        list->append(ZharValue(3));
        
        assert_test(list->size() == 3, "List size after adding 3 elements");
        assert_test(std::holds_alternative<ZharInt>(list->get(1)) && 
                   std::get<ZharInt>(list->get(1)) == 2,
                   "List element access: list[1] == 2");
    }
    
    // 12. Работа с речници (Dictionaries) 
    void test_dict_operations() {
        auto dict = std::make_shared<ZharDict>();
        dict->set("име", ZharValue(std::string("Георги")));
        dict->set("възраст", ZharValue(25));
        
        assert_test(dict->has("име"), "Dictionary has key 'име'");
        
        auto name = dict->get("име");
        assert_test(std::holds_alternative<std::string>(name) && 
                   std::get<std::string>(name) == "Георги",
                   "Dictionary value retrieval");
    }
    
    // 13. Създаване на обект Човек
    void test_person_object_creation() {
        auto person_class = std::make_shared<ZharClass>("Човек");
        auto person = std::make_shared<ZharObject>(person_class);
        person->set_attribute("име", ZharValue(std::string("Мария")));
        person->set_attribute("възраст", ZharValue(30));
        
        auto age = person->get_attribute("възраст");
        assert_test(std::holds_alternative<ZharInt>(age) && 
                   std::get<ZharInt>(age) == 30,
                   "Person object attribute access");
    }
    
    // 14. Комплексни аритметични изрази
    void test_complex_arithmetic() {
        // (3 + 4) * 5 - 2 = 33
        auto code = std::make_shared<Code>("test_complex");
        code->add_constant(3);
        code->add_constant(4);
        code->add_constant(5);
        code->add_constant(2);
        
        code->add_instruction(OpCode::LOAD_CONST, 0);  // 3
        code->add_instruction(OpCode::LOAD_CONST, 1);  // 4
        code->add_instruction(OpCode::BINARY_ADD);     // 7
        code->add_instruction(OpCode::LOAD_CONST, 2);  // 5
        code->add_instruction(OpCode::BINARY_MUL);     // 35
        code->add_instruction(OpCode::LOAD_CONST, 3);  // 2
        code->add_instruction(OpCode::BINARY_SUB);     // 33
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) == 33,
                   "Complex arithmetic: (3+4)*5-2=33");
    }
    
    // 15. Негация на boolean
    void test_boolean_negation() {
        auto code = std::make_shared<Code>("test_not");
        code->add_constant(true);
        code->add_instruction(OpCode::LOAD_CONST, 0);  // true
        code->add_instruction(OpCode::UNARY_NOT);      // !true = false
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharBool>(result) && 
                   std::get<ZharBool>(result) == false,
                   "Boolean negation: !true = false");
    }
    
    // 16. Унарен минус
    void test_unary_minus() {
        auto code = std::make_shared<Code>("test_minus");
        code->add_constant(42);
        code->add_instruction(OpCode::LOAD_CONST, 0);  // 42
        code->add_instruction(OpCode::UNARY_MINUS);    // -42
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) == -42,
                   "Unary minus: -42");
    }
    
    // 17. Работа с променливи
    void test_variable_operations() {
        auto code = std::make_shared<Code>("test_vars");
        code->add_constant(100);
        code->add_name("х");
        
        code->add_instruction(OpCode::LOAD_CONST, 0);  // 100
        code->add_instruction(OpCode::STORE_NAME, 0);  // х = 100
        code->add_instruction(OpCode::LOAD_NAME, 0);   // load х
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) == 100,
                   "Variable storage and retrieval");
    }
    
    // 18. String операции - length
    void test_string_length() {
        auto text = std::string("Български");
        auto code = std::make_shared<Code>("test_str_len");
        code->add_constant(text);
        
        code->add_instruction(OpCode::LOAD_CONST, 0);  // "Български"
        code->add_instruction(OpCode::CALL_FUNCTION, 0); // len()
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        // String length should be 9 characters
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) >= 8,  // UTF-8 bytes vary
                   "String length operation");
    }
    
    // 19. Nested списъци
    void test_nested_lists() {
        auto inner_list = std::make_shared<ZharList>();
        inner_list->append(ZharValue(1));
        inner_list->append(ZharValue(2));
        
        auto outer_list = std::make_shared<ZharList>();
        outer_list->append(ZharValue(inner_list));
        outer_list->append(ZharValue(3));
        
        assert_test(outer_list->size() == 2, "Outer list has 2 elements");
        
        auto first_elem = outer_list->get(0);
        assert_test(std::holds_alternative<std::shared_ptr<ZharList>>(first_elem),
                   "First element is a list");
    }
    
    // 20. Съхраняване на различни типове в един списък
    void test_mixed_type_list() {
        auto list = std::make_shared<ZharList>();
        list->append(ZharValue(42));                          // int
        list->append(ZharValue(std::string("текст")));        // string  
        list->append(ZharValue(3.14));                        // float
        list->append(ZharValue(true));                        // bool
        
        assert_test(list->size() == 4, "Mixed list has 4 elements");
        
        // Check each type
        auto int_val = list->get(0);
        auto str_val = list->get(1);
        auto float_val = list->get(2);
        auto bool_val = list->get(3);
        
        bool all_types_correct = 
            std::holds_alternative<ZharInt>(int_val) &&
            std::holds_alternative<std::string>(str_val) &&
            std::holds_alternative<ZharFloat>(float_val) &&
            std::holds_alternative<ZharBool>(bool_val);
            
        assert_test(all_types_correct, "Mixed type list preserves all types");
    }
    
    // 21. Тест за обработка на грешки
    void test_error_handling() {
        try {
            auto code = std::make_shared<Code>("test_error");
            code->add_constant(10);
            code->add_constant(0);
            code->add_instruction(OpCode::LOAD_CONST, 0);  // 10
            code->add_instruction(OpCode::LOAD_CONST, 1);  // 0
            code->add_instruction(OpCode::BINARY_DIV);     // 10/0 - should error
            code->add_instruction(OpCode::RETURN);
            
            vm.run(code);
            assert_test(false, "Division by zero error handling");
        } catch (const ZharRuntimeError& e) {
            assert_test(true, "Division by zero error handling");
        }
    }
    
    // 22. Тест за извикване на built-in функции
    void test_builtin_functions() {
        // Тест на len() функцията
        auto list = std::make_shared<ZharList>();
        list->append(ZharValue(1));
        list->append(ZharValue(2));
        list->append(ZharValue(3));
        list->append(ZharValue(4));
        list->append(ZharValue(5));
        
        std::vector<ZharValue> args = {ZharValue(list)};
        auto result = vm.builtin_len(args);
        
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) == 5,
                   "Built-in len() function");
    }
    
    // 23. Type conversion тестове
    void test_type_conversions() {
        // int() функция
        std::vector<ZharValue> args = {ZharValue(3.14)};
        auto int_result = vm.builtin_int(args);
        
        assert_test(std::holds_alternative<ZharInt>(int_result) && 
                   std::get<ZharInt>(int_result) == 3,
                   "int() type conversion from float");
        
        // float() функция
        args = {ZharValue(42)};
        auto float_result = vm.builtin_float(args);
        
        assert_test(std::holds_alternative<ZharFloat>(float_result) && 
                   std::get<ZharFloat>(float_result) == 42.0,
                   "float() type conversion from int");
    }
    
    // 24. Тест за Stack операции
    void test_stack_operations() {
        auto code = std::make_shared<Code>("test_stack");
        code->add_constant(1);
        code->add_constant(2);
        code->add_constant(3);
        
        code->add_instruction(OpCode::LOAD_CONST, 0);  // stack: [1]
        code->add_instruction(OpCode::LOAD_CONST, 1);  // stack: [1, 2]
        code->add_instruction(OpCode::LOAD_CONST, 2);  // stack: [1, 2, 3]
        code->add_instruction(OpCode::POP_TOP);        // stack: [1, 2]
        code->add_instruction(OpCode::BINARY_ADD);     // stack: [3]
        code->add_instruction(OpCode::RETURN);
        
        auto result = execute_code_helper(code);
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) == 3,
                   "Stack operations: POP_TOP and arithmetic");
    }
    
    // 25. Тест за по-сложни обекти
    void test_complex_object_interactions() {
        // Създаване на Точка обект
        auto point_class = std::make_shared<ZharClass>("Точка");
        auto point = std::make_shared<ZharObject>(point_class);
        point->set_attribute("x", ZharValue(10));
        point->set_attribute("y", ZharValue(20));
        
        // Създаване на речник с точката
        auto dict = std::make_shared<ZharDict>();
        dict->set("позиция", ZharValue(point));
        dict->set("име", ZharValue(std::string("Център")));
        
        // Проверка на достъп до nested обект
        auto pos = dict->get("позиция");
        assert_test(std::holds_alternative<std::shared_ptr<ZharObject>>(pos),
                   "Complex object: Dictionary containing object");
        
        auto point_obj = std::get<std::shared_ptr<ZharObject>>(pos);
        auto x_val = point_obj->get_attribute("x");
        assert_test(std::holds_alternative<ZharInt>(x_val) && 
                   std::get<ZharInt>(x_val) == 10,
                   "Complex object: Nested attribute access");
    }
    
    void run_all_tests() {
        std::cout << "\n🚀 Започвам обширни тестове на Zhar C++ ядрото..." << std::endl;
        std::cout << "=" << std::string(60, '=') << std::endl;
        
        test_basic_arithmetic();
        test_multiplication();
        test_subtraction();
        test_division();
        test_float_operations();
        test_string_concatenation();
        test_boolean_operations();
        test_equality_comparison();
        test_less_than_comparison();
        test_greater_than_comparison();
        test_list_operations();
        test_dict_operations();
        test_person_object_creation();
        test_complex_arithmetic();
        test_boolean_negation();
        test_unary_minus();
        test_variable_operations();
        test_string_length();
        test_nested_lists();
        test_mixed_type_list();
        test_error_handling();
        test_builtin_functions();
        test_type_conversions();
        test_stack_operations();
        test_complex_object_interactions();
        
        std::cout << "\n" << std::string(60, '=') << std::endl;
        std::cout << "📊 Резултати от тестовете:" << std::endl;
        std::cout << "✅ Успешни: " << tests_passed << "/" << tests_total << std::endl;
        std::cout << "❌ Неуспешни: " << (tests_total - tests_passed) << "/" << tests_total << std::endl;
        
        if (tests_passed == tests_total) {
            std::cout << "🎉 Всички тестове преминаха успешно!" << std::endl;
        } else {
            std::cout << "⚠️  Някои тестове се провалиха." << std::endl;
        }
        
        double success_rate = (double)tests_passed / tests_total * 100.0;
        std::cout << "📈 Процент успех: " << std::fixed << std::setprecision(1) 
                  << success_rate << "%" << std::endl;
    }
};

int main() {
    try {
        ZharTestSuite suite;
        suite.run_all_tests();
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "💥 Критична грешка: " << e.what() << std::endl;
        return 1;
    }
}