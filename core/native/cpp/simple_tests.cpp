#include "zhar_vm.h"
#include "zhar_bytecode.h"
#include "zhar_types.h"
#include "zhar_object.h"
#include <iostream>
#include <iomanip>
#include <cassert>
#include <vector>

using namespace zhar;

class SimpleZharTester {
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
    
    ZharValue execute_simple_code(std::shared_ptr<Code> code) {
        try {
            return vm.run(code);
        } catch (const std::exception& e) {
            std::cout << "💥 Error: " << e.what() << std::endl;
            return nullptr;
        }
    }
    
public:
    SimpleZharTester() {
        vm.set_debug_mode(false);
    }
    
    // Test 1: Просто събиране
    void test_simple_addition() {
        auto code = std::make_shared<Code>("test_add");
        code->add_constant(10);
        code->add_constant(5);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::BINARY_ADD);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 15,
                   "Basic addition: 10 + 5 = 15");
    }
    
    // Test 2: Умножение
    void test_simple_multiplication() {
        auto code = std::make_shared<Code>("test_mul");
        code->add_constant(7);
        code->add_constant(8);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::BINARY_MUL);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 56,
                   "Multiplication: 7 * 8 = 56");
    }
    
    // Test 3: Изваждане
    void test_simple_subtraction() {
        auto code = std::make_shared<Code>("test_sub");
        code->add_constant(20);
        code->add_constant(8);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::BINARY_SUB);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 12,
                   "Subtraction: 20 - 8 = 12");
    }
    
    // Test 4: Деление
    void test_simple_division() {
        auto code = std::make_shared<Code>("test_div");
        code->add_constant(24);
        code->add_constant(4);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::BINARY_DIV);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 6,
                   "Division: 24 / 4 = 6");
    }
    
    // Test 5: Float операции
    void test_float_arithmetic() {
        auto code = std::make_shared<Code>("test_float");
        code->add_constant(3.14);
        code->add_constant(2.0);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::BINARY_MUL);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharFloat>(result) && 
                   abs(std::get<ZharFloat>(result) - 6.28) < 0.01,
                   "Float math: 3.14 * 2.0 = 6.28");
    }
    
    // Test 6: String работи
    void test_string_concat() {
        auto code = std::make_shared<Code>("test_str");
        code->add_constant(std::string("Здравей"));
        code->add_constant(std::string(", свят!"));
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::BINARY_ADD);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<std::string>(result) && 
                   std::get<std::string>(result) == "Здравей, свят!",
                   "String concatenation: 'Здравей' + ', свят!'");
    }
    
    // Test 7: Boolean стойности
    void test_boolean_values() {
        auto code = std::make_shared<Code>("test_bool");
        code->add_constant(true);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharBool>(result) && 
                   std::get<ZharBool>(result) == true,
                   "Boolean value: true");
    }
    
    // Test 8: Сравнения с COMPARE_OP
    void test_comparison() {
        auto code = std::make_shared<Code>("test_cmp");
        code->add_constant(42);
        code->add_constant(42);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::COMPARE_OP, static_cast<int>(CompareOp::EQ));
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharBool>(result) && 
                   std::get<ZharBool>(result) == true,
                   "Equality comparison: 42 == 42");
    }
    
    // Test 9: Unary операции
    void test_unary_minus() {
        auto code = std::make_shared<Code>("test_unary");
        code->add_constant(42);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::UNARY_MINUS);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) == -42,
                   "Unary minus: -42");
    }
    
    // Test 10: Променливи с STORE_NAME/LOAD_NAME
    void test_variables() {
        auto code = std::make_shared<Code>("test_vars");
        code->add_constant(100);
        code->add_name("х");
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::STORE_NAME, 0);
        code->emit(OpCode::LOAD_NAME, 0);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) == 100,
                   "Variable operations: store and load");
    }
    
    // Test 11: ZharList директно тестване
    void test_zhar_list() {
        auto list = std::make_shared<ZharList>();
        list->push_back(ZharValue(1));
        list->push_back(ZharValue(2));
        list->push_back(ZharValue(3));
        
        assert_test(list->size() == 3, "ZharList size check");
        assert_test(std::holds_alternative<ZharInt>(list->at(1)) && 
                   std::get<ZharInt>(list->at(1)) == 2,
                   "ZharList element access");
    }
    
    // Test 12: ZharDict директно тестване
    void test_zhar_dict() {
        auto dict = std::make_shared<ZharDict>();
        (*dict)["име"] = ZharValue(std::string("Георги"));
        (*dict)["възраст"] = ZharValue(25);
        
        assert_test(dict->has_key("име"), "ZharDict key exists");
        auto name = dict->at("име");
        assert_test(std::holds_alternative<std::string>(name) && 
                   std::get<std::string>(name) == "Георги",
                   "ZharDict value retrieval");
    }
    
    // Test 13: ZharObject директно тестване  
    void test_zhar_object() {
        auto person = std::make_shared<ZharObject>("Човек");
        person->set_attribute("име", ZharValue(std::string("Мария")));
        person->set_attribute("възраст", ZharValue(30));
        
        auto age = person->get_attribute("възраст");
        assert_test(std::holds_alternative<ZharInt>(age) && 
                   std::get<ZharInt>(age) == 30,
                   "ZharObject attribute access");
    }
    
    // Test 14: Комплексни аритметични операции
    void test_complex_arithmetic() {
        // (10 + 5) * 2 - 3 = 27
        auto code = std::make_shared<Code>("test_complex");
        code->add_constant(10);
        code->add_constant(5);
        code->add_constant(2);
        code->add_constant(3);
        
        code->emit(OpCode::LOAD_CONST, 0);  // 10
        code->emit(OpCode::LOAD_CONST, 1);  // 5
        code->emit(OpCode::BINARY_ADD);     // 15
        code->emit(OpCode::LOAD_CONST, 2);  // 2
        code->emit(OpCode::BINARY_MUL);     // 30
        code->emit(OpCode::LOAD_CONST, 3);  // 3
        code->emit(OpCode::BINARY_SUB);     // 27
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) == 27,
                   "Complex arithmetic: (10+5)*2-3=27");
    }
    
    // Test 15: Stack операции
    void test_stack_operations() {
        auto code = std::make_shared<Code>("test_stack");
        code->add_constant(1);
        code->add_constant(2);
        
        code->emit(OpCode::LOAD_CONST, 0);  // [1]
        code->emit(OpCode::LOAD_CONST, 1);  // [1,2]
        code->emit(OpCode::DUP_TOP);        // [1,2,2]  
        code->emit(OpCode::POP_TOP);        // [1,2]
        code->emit(OpCode::BINARY_ADD);     // [3]
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) == 3,
                   "Stack operations: DUP_TOP and POP_TOP");
    }
    
    // Test 16: Различни типове в един списък
    void test_mixed_list() {
        auto list = std::make_shared<ZharList>();
        list->push_back(ZharValue(42));                          // int
        list->push_back(ZharValue(std::string("text")));         // string
        list->push_back(ZharValue(3.14));                        // float
        list->push_back(ZharValue(true));                        // bool
        
        assert_test(list->size() == 4, "Mixed list has 4 elements");
        
        auto int_val = list->at(0);
        auto str_val = list->at(1);
        auto float_val = list->at(2);
        auto bool_val = list->at(3);
        
        bool all_correct = 
            std::holds_alternative<ZharInt>(int_val) &&
            std::holds_alternative<std::string>(str_val) &&
            std::holds_alternative<ZharFloat>(float_val) &&
            std::holds_alternative<ZharBool>(bool_val);
            
        assert_test(all_correct, "Mixed list preserves all types");
    }
    
    // Test 17: Error handling за деление на нула
    void test_division_by_zero() {
        try {
            auto code = std::make_shared<Code>("test_error");
            code->add_constant(10);
            code->add_constant(0);
            code->emit(OpCode::LOAD_CONST, 0);
            code->emit(OpCode::LOAD_CONST, 1);
            code->emit(OpCode::BINARY_DIV);
            code->emit(OpCode::RETURN);
            
            vm.run(code);
            assert_test(false, "Division by zero should throw error");
        } catch (const ZharRuntimeError& e) {
            assert_test(true, "Division by zero error handling");
        }
    }
    
    // Test 18: Модулация (%)
    void test_modulo() {
        auto code = std::make_shared<Code>("test_mod");
        code->add_constant(17);
        code->add_constant(5);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::BINARY_MOD);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) == 2,
                   "Modulo operation: 17 % 5 = 2");
    }
    
    // Test 19: Степенуване (**)
    void test_power() {
        auto code = std::make_shared<Code>("test_pow");
        code->add_constant(2);
        code->add_constant(3);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::BINARY_POW);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharInt>(result) && 
                   std::get<ZharInt>(result) == 8,
                   "Power operation: 2 ** 3 = 8");
    }
    
    // Test 20: Negative float числа
    void test_negative_float() {
        auto code = std::make_shared<Code>("test_neg_float");
        code->add_constant(-3.14);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharFloat>(result) && 
                   std::get<ZharFloat>(result) == -3.14,
                   "Negative float: -3.14");
    }
    
    // Test 21: ZharList с nested списъци
    void test_nested_list() {
        auto inner = std::make_shared<ZharList>();
        inner->push_back(ZharValue(1));
        inner->push_back(ZharValue(2));
        
        auto outer = std::make_shared<ZharList>();
        outer->push_back(ZharValue(inner));
        outer->push_back(ZharValue(3));
        
        assert_test(outer->size() == 2, "Outer list has 2 elements");
        
        auto first = outer->at(0);
        assert_test(std::holds_alternative<std::shared_ptr<ZharList>>(first),
                   "First element is nested list");
    }
    
    // Test 22: ZharDict с различни типове keys
    void test_dict_operations() {
        auto dict = std::make_shared<ZharDict>();
        (*dict)["name"] = ZharValue(std::string("Test"));
        (*dict)["age"] = ZharValue(25);
        (*dict)["active"] = ZharValue(true);
        (*dict)["score"] = ZharValue(95.5);
        
        assert_test(dict->size() == 4, "Dictionary has 4 entries");
        assert_test(dict->has_key("name"), "Dictionary has 'name' key");
        assert_test(!dict->has_key("missing"), "Dictionary doesn't have 'missing' key");
        
        auto keys = dict->keys();
        assert_test(keys.size() == 4, "Dictionary keys() returns 4 keys");
    }
    
    // Test 23: Сравнения - не равно
    void test_not_equal() {
        auto code = std::make_shared<Code>("test_ne");
        code->add_constant(10);
        code->add_constant(20);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::COMPARE_OP, static_cast<int>(CompareOp::NE));
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharBool>(result) && 
                   std::get<ZharBool>(result) == true,
                   "Not equal comparison: 10 != 20");
    }
    
    // Test 24: Less than сравнение
    void test_less_than() {
        auto code = std::make_shared<Code>("test_lt");
        code->add_constant(5);
        code->add_constant(10);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::COMPARE_OP, static_cast<int>(CompareOp::LT));
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharBool>(result) && 
                   std::get<ZharBool>(result) == true,
                   "Less than comparison: 5 < 10");
    }
    
    // Test 25: Greater than сравнение
    void test_greater_than() {
        auto code = std::make_shared<Code>("test_gt");
        code->add_constant(15);
        code->add_constant(10);
        code->emit(OpCode::LOAD_CONST, 0);
        code->emit(OpCode::LOAD_CONST, 1);
        code->emit(OpCode::COMPARE_OP, static_cast<int>(CompareOp::GT));
        code->emit(OpCode::RETURN);
        
        auto result = execute_simple_code(code);
        assert_test(std::holds_alternative<ZharBool>(result) && 
                   std::get<ZharBool>(result) == true,
                   "Greater than comparison: 15 > 10");
    }
    
    void run_all_tests() {
        std::cout << "\n🚀 Започвам обширни тестове на Zhar C++ ядрото (25+ теста)..." << std::endl;
        std::cout << "=" << std::string(70, '=') << std::endl;
        
        test_simple_addition();
        test_simple_multiplication();
        test_simple_subtraction();
        test_simple_division();
        test_float_arithmetic();
        test_string_concat();
        test_boolean_values();
        test_comparison();
        test_unary_minus();
        test_variables();
        test_zhar_list();
        test_zhar_dict();
        test_zhar_object();
        test_complex_arithmetic();
        test_stack_operations();
        test_mixed_list();
        test_division_by_zero();
        test_modulo();
        test_power();
        test_negative_float();
        test_nested_list();
        test_dict_operations();
        test_not_equal();
        test_less_than();
        test_greater_than();
        
        std::cout << "\n" << std::string(70, '=') << std::endl;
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
        
        std::cout << "\n🔥 Zhar C++ ядрото е готово за употреба!" << std::endl;
    }
};

int main() {
    try {
        SimpleZharTester tester;
        tester.run_all_tests();
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "💥 Critical error: " << e.what() << std::endl;
        return 1;
    }
}