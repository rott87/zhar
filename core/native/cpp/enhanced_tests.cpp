#include "zhar_vm.h"
#include "zhar_bytecode.h"
#include "zhar_types.h"
#include "zhar_object.h"
#include <iostream>
#include <iomanip>

using namespace zhar;

void test_enhanced_features() {
    std::cout << "\n🚀 Тестване на подобрените функции на Zhar C++ ядрото..." << std::endl;
    std::cout << std::string(70, '=') << std::endl;
    
    ZharVM vm;
    vm.set_debug_mode(false);
    
    int passed = 0, total = 0;
    auto test = [&](bool condition, const std::string& name) {
        total++;
        if (condition) {
            passed++;
            std::cout << "✅ " << name << " - PASSED" << std::endl;
        } else {
            std::cout << "❌ " << name << " - FAILED" << std::endl;
        }
    };
    
    // Test 1: range(5) 
    {
        try {
            std::vector<ZharValue> args = {ZharValue(5)};
            auto result = vm.builtin_range(args);
            auto list = std::get<std::shared_ptr<ZharList>>(result);
            
            bool correct = list->size() == 5;
            if (correct) {
                for (size_t i = 0; i < 5; i++) {
                    if (!std::holds_alternative<ZharInt>(list->at(i)) || 
                        std::get<ZharInt>(list->at(i)) != static_cast<int64_t>(i)) {
                        correct = false;
                        break;
                    }
                }
            }
            test(correct, "range(5) produces [0,1,2,3,4]");
        } catch (...) {
            test(false, "range(5) produces [0,1,2,3,4]");
        }
    }
    
    // Test 2: range(2, 8) 
    {
        try {
            std::vector<ZharValue> args = {ZharValue(2), ZharValue(8)};
            auto result = vm.builtin_range(args);
            auto list = std::get<std::shared_ptr<ZharList>>(result);
            
            bool correct = list->size() == 6;
            if (correct) {
                for (size_t i = 0; i < 6; i++) {
                    if (!std::holds_alternative<ZharInt>(list->at(i)) || 
                        std::get<ZharInt>(list->at(i)) != static_cast<int64_t>(i + 2)) {
                        correct = false;
                        break;
                    }
                }
            }
            test(correct, "range(2, 8) produces [2,3,4,5,6,7]");
        } catch (...) {
            test(false, "range(2, 8) produces [2,3,4,5,6,7]");
        }
    }
    
    // Test 3: range(0, 10, 2)
    {
        try {
            std::vector<ZharValue> args = {ZharValue(0), ZharValue(10), ZharValue(2)};
            auto result = vm.builtin_range(args);
            auto list = std::get<std::shared_ptr<ZharList>>(result);
            
            bool correct = list->size() == 5;
            if (correct) {
                std::vector<int64_t> expected = {0, 2, 4, 6, 8};
                for (size_t i = 0; i < 5; i++) {
                    if (!std::holds_alternative<ZharInt>(list->at(i)) || 
                        std::get<ZharInt>(list->at(i)) != expected[i]) {
                        correct = false;
                        break;
                    }
                }
            }
            test(correct, "range(0, 10, 2) produces [0,2,4,6,8]");
        } catch (...) {
            test(false, "range(0, 10, 2) produces [0,2,4,6,8]");
        }
    }
    
    // Test 4: min() with multiple args
    {
        try {
            std::vector<ZharValue> args = {ZharValue(5), ZharValue(2), ZharValue(8), ZharValue(1), ZharValue(9)};
            auto result = vm.builtin_min(args);
            
            test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 1,
                "min(5, 2, 8, 1, 9) = 1");
        } catch (...) {
            test(false, "min(5, 2, 8, 1, 9) = 1");
        }
    }
    
    // Test 5: min() with list
    {
        try {
            auto list = std::make_shared<ZharList>();
            list->push_back(ZharValue(10));
            list->push_back(ZharValue(3));
            list->push_back(ZharValue(7));
            list->push_back(ZharValue(1));
            list->push_back(ZharValue(5));
            
            std::vector<ZharValue> args = {ZharValue(list)};
            auto result = vm.builtin_min(args);
            
            test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 1,
                "min([10,3,7,1,5]) = 1");
        } catch (...) {
            test(false, "min([10,3,7,1,5]) = 1");
        }
    }
    
    // Test 6: max() with multiple args
    {
        try {
            std::vector<ZharValue> args = {ZharValue(5), ZharValue(2), ZharValue(8), ZharValue(1), ZharValue(9)};
            auto result = vm.builtin_max(args);
            
            test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 9,
                "max(5, 2, 8, 1, 9) = 9");
        } catch (...) {
            test(false, "max(5, 2, 8, 1, 9) = 9");
        }
    }
    
    // Test 7: max() with list  
    {
        try {
            auto list = std::make_shared<ZharList>();
            list->push_back(ZharValue(10));
            list->push_back(ZharValue(3));
            list->push_back(ZharValue(7));
            list->push_back(ZharValue(15));
            list->push_back(ZharValue(5));
            
            std::vector<ZharValue> args = {ZharValue(list)};
            auto result = vm.builtin_max(args);
            
            test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 15,
                "max([10,3,7,15,5]) = 15");
        } catch (...) {
            test(false, "max([10,3,7,15,5]) = 15");
        }
    }
    
    // Test 8: sum() with list
    {
        try {
            auto list = std::make_shared<ZharList>();
            list->push_back(ZharValue(1));
            list->push_back(ZharValue(2));
            list->push_back(ZharValue(3));
            list->push_back(ZharValue(4));
            list->push_back(ZharValue(5));
            
            std::vector<ZharValue> args = {ZharValue(list)};
            auto result = vm.builtin_sum(args);
            
            test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 15,
                "sum([1,2,3,4,5]) = 15");
        } catch (...) {
            test(false, "sum([1,2,3,4,5]) = 15");
        }
    }
    
    // Test 9: sum() with start value
    {
        try {
            auto list = std::make_shared<ZharList>();
            list->push_back(ZharValue(1));
            list->push_back(ZharValue(2));
            list->push_back(ZharValue(3));
            
            std::vector<ZharValue> args = {ZharValue(list), ZharValue(10)};
            auto result = vm.builtin_sum(args);
            
            test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 16,
                "sum([1,2,3], 10) = 16");
        } catch (...) {
            test(false, "sum([1,2,3], 10) = 16");
        }
    }
    
    // Test 10: round() integer result
    {
        try {
            std::vector<ZharValue> args = {ZharValue(3.7)};
            auto result = vm.builtin_round(args);
            
            test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 4,
                "round(3.7) = 4");
        } catch (...) {
            test(false, "round(3.7) = 4");
        }
    }
    
    // Test 11: round() with digits
    {
        try {
            std::vector<ZharValue> args = {ZharValue(3.14159), ZharValue(2)};
            auto result = vm.builtin_round(args);
            
            test(std::holds_alternative<ZharFloat>(result) && 
                 abs(std::get<ZharFloat>(result) - 3.14) < 0.001,
                "round(3.14159, 2) = 3.14");
        } catch (...) {
            test(false, "round(3.14159, 2) = 3.14");
        }
    }
    
    // Test 12: Mathematical functions  
    {
        try {
            std::vector<ZharValue> args = {ZharValue(16)};
            auto result = vm.builtin_sqrt(args);
            
            test(std::holds_alternative<ZharFloat>(result) && 
                 abs(std::get<ZharFloat>(result) - 4.0) < 0.001,
                "sqrt(16) = 4.0");
        } catch (...) {
            test(false, "sqrt(16) = 4.0");
        }
    }
    
    // Test 13: abs() function
    {
        try {
            std::vector<ZharValue> args = {ZharValue(-42)};
            auto result = vm.builtin_abs(args);
            
            test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 42,
                "abs(-42) = 42");
        } catch (...) {
            test(false, "abs(-42) = 42");
        }
    }
    
    // Test 14: len() function
    {
        try {
            auto list = std::make_shared<ZharList>();
            list->push_back(ZharValue(1));
            list->push_back(ZharValue(2));
            list->push_back(ZharValue(3));
            list->push_back(ZharValue(4));
            
            std::vector<ZharValue> args = {ZharValue(list)};
            auto result = vm.builtin_len(args);
            
            test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 4,
                "len([1,2,3,4]) = 4");
        } catch (...) {
            test(false, "len([1,2,3,4]) = 4");
        }
    }
    
    // Test 15: str() function
    {
        try {
            std::vector<ZharValue> args = {ZharValue(123)};
            auto result = vm.builtin_str(args);
            
            test(std::holds_alternative<std::string>(result) && 
                 std::get<std::string>(result) == "123",
                "str(123) = '123'");
        } catch (...) {
            test(false, "str(123) = '123'");
        }
    }
    
    // Test 16: int() function
    {
        try {
            std::vector<ZharValue> args = {ZharValue(3.8)};
            auto result = vm.builtin_int(args);
            
            test(std::holds_alternative<ZharInt>(result) && std::get<ZharInt>(result) == 3,
                "int(3.8) = 3");
        } catch (...) {
            test(false, "int(3.8) = 3");
        }
    }
    
    // Test 17: float() function  
    {
        try {
            std::vector<ZharValue> args = {ZharValue(42)};
            auto result = vm.builtin_float(args);
            
            test(std::holds_alternative<ZharFloat>(result) && 
                 abs(std::get<ZharFloat>(result) - 42.0) < 0.001,
                "float(42) = 42.0");
        } catch (...) {
            test(false, "float(42) = 42.0");
        }
    }
    
    // Test 18: bool() function
    {
        try {
            std::vector<ZharValue> args = {ZharValue(0)};
            auto result = vm.builtin_bool(args);
            
            test(std::holds_alternative<ZharBool>(result) && std::get<ZharBool>(result) == false,
                "bool(0) = false");
        } catch (...) {
            test(false, "bool(0) = false");
        }
    }
    
    // Test 19: type() function
    {
        try {
            std::vector<ZharValue> args = {ZharValue(42)};
            auto result = vm.builtin_type(args);
            
            test(std::holds_alternative<std::string>(result) && 
                 std::get<std::string>(result).find("int") != std::string::npos,
                "type(42) contains 'int'");
        } catch (...) {
            test(false, "type(42) contains 'int'");
        }
    }
    
    // Test 20: Trigonometric functions
    {
        try {
            std::vector<ZharValue> args = {ZharValue(0)};
            auto result = vm.builtin_sin(args);
            
            test(std::holds_alternative<ZharFloat>(result) && 
                 abs(std::get<ZharFloat>(result) - 0.0) < 0.001,
                "sin(0) = 0.0");
        } catch (...) {
            test(false, "sin(0) = 0.0");
        }
    }
    
    std::cout << "\n" << std::string(70, '=') << std::endl;
    std::cout << "📊 Резултати от подобрените функции:" << std::endl;
    std::cout << "✅ Успешни: " << passed << "/" << total << std::endl;
    std::cout << "❌ Неуспешни: " << (total - passed) << "/" << total << std::endl;
    
    if (passed == total) {
        std::cout << "🎉 Всички нови функции работят перфектно!" << std::endl;
    } else {
        std::cout << "⚠️  Някои нови функции имат проблеми." << std::endl;
    }
    
    double success_rate = (double)passed / total * 100.0;
    std::cout << "📈 Процент успех: " << std::fixed << std::setprecision(1) 
              << success_rate << "%" << std::endl;
              
    std::cout << "\n🔥 Подобрено Zhar C++ ядро v2.0 - готово!" << std::endl;
}

int main() {
    try {
        test_enhanced_features();
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Critical error: " << e.what() << std::endl;
        return 1;
    }
}