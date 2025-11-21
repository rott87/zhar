/**
 * ЖАР C++ Core v2 - Embedding Example
 * 
 * Пример за вграждане на ЖАР в C++ приложение
 * 
 * Компилиране:
 *   g++ -std=c++20 embedding_example.cpp -L. -lzhar_cpp_core -o embedding_example
 */

#include "../ffi/cpp_wrapper.h"
#include <iostream>
#include <vector>
#include <string>

using namespace zhar;

// Примерна C++ функция, която може да се извиква от ЖАР
double calculate_sum(const std::vector<double>& numbers) {
    double sum = 0.0;
    for (double num : numbers) {
        sum += num;
    }
    return sum;
}

int main() {
    std::cout << "=== ЖАР C++ Core - Embedding Example ===\n\n";
    
    try {
        // 1. Създаване на Engine
        std::cout << "1. Creating Engine...\n";
        Engine engine;
        
        // 2. Изпълнение на прост код
        std::cout << "\n2. Executing simple code:\n";
        auto result1 = engine.eval("печат(42 + 10)");
        if (result1.has_value()) {
            std::cout << "   Result: " << result1->to_string() << "\n";
        } else {
            std::cout << "   Error: " << result1.error() << "\n";
        }
        
        // 3. Работа с глобални променливи
        std::cout << "\n3. Working with global variables:\n";
        engine.set_global("x", Value(100.0));
        engine.set_global("y", Value(200.0));
        
        auto result2 = engine.eval("x + y");
        if (result2.has_value()) {
            std::cout << "   x + y = " << result2->as_number() << "\n";
        }
        
        // 4. Използване на Module за многократно изпълнение
        std::cout << "\n4. Using Module for repeated execution:\n";
        auto module_result = Module::compile("печат(x * 2)");
        if (module_result.has_value()) {
            Module module = module_result.value();
            
            // Изпълняваме модула няколко пъти с различни стойности
            for (int i = 1; i <= 3; ++i) {
                engine.set_global("x", Value(static_cast<double>(i * 10)));
                auto exec_result = module.execute_with(engine.vm());
                if (exec_result.has_value()) {
                    std::cout << "   Iteration " << i << ": executed\n";
                }
            }
        } else {
            std::cout << "   Compilation error: " << module_result.error() << "\n";
        }
        
        // 5. Използване на ParallelEngine за паралелни задачи
        std::cout << "\n5. Using ParallelEngine:\n";
        ParallelEngine parallel_engine(4);
        
        // Изпълняваме няколко задачи паралелно
        std::vector<std::string> tasks = {
            "печат(1)",
            "печат(2)",
            "печат(3)",
            "печат(4)"
        };
        
        for (const auto& task : tasks) {
            parallel_engine.eval(task);
        }
        
        // Изчакваме завършването на всички задачи
        parallel_engine.wait_all_tasks();
        
        auto stats = parallel_engine.get_stats();
        std::cout << "   Completed " << stats.completed_tasks << " tasks\n";
        
        // 6. Error handling
        std::cout << "\n6. Error handling:\n";
        auto error_result = engine.eval("невалиден код");
        if (!error_result.has_value()) {
            std::cout << "   Caught error (expected): " << error_result.error() << "\n";
        }
        
        std::cout << "\n=== Example completed successfully ===\n";
        return 0;
        
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }
}

