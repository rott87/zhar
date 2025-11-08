#include "zhar_exception_enhanced.h"
#include <iostream>
#include <cassert>

using namespace zhar;

// Test function that will be traced in stack
ZharValue divide_numbers(const ZharValue& a, const ZharValue& b) {
    ZHAR_NESTED_FRAME_GUARD("divide_numbers");
    ZHAR_ADD_LOCAL_VAR("a", a);
    ZHAR_ADD_LOCAL_VAR("b", b);
    
    if (std::holds_alternative<long>(a) && std::holds_alternative<long>(b)) {
        long num_a = std::get<long>(a);
        long num_b = std::get<long>(b);
        
        ZHAR_ADD_LOCAL_VAR("num_a", ZharValue{num_a});
        ZHAR_ADD_LOCAL_VAR("num_b", ZharValue{num_b});
        
        if (num_b == 0) {
            ZHAR_THROW_RUNTIME("Division by zero", "Деление на нула не е позволено");
        }
        
        return ZharValue{num_a / num_b};
    }
    
    ZHAR_THROW_TYPE("Invalid types for division", "Невалидни типове за деление");
}

ZharValue calculate_expression(const ZharValue& x, const ZharValue& y, const ZharValue& z) {
    ZHAR_NESTED_FRAME_GUARD("calculate_expression");
    ZHAR_ADD_LOCAL_VAR("x", x);
    ZHAR_ADD_LOCAL_VAR("y", y);
    ZHAR_ADD_LOCAL_VAR("z", z);
    
    // Calculate (x + y) / z
    if (std::holds_alternative<long>(x) && std::holds_alternative<long>(y)) {
        long sum = std::get<long>(x) + std::get<long>(y);
        ZHAR_ADD_LOCAL_VAR("sum", ZharValue{sum});
        
        return divide_numbers(ZharValue{sum}, z);
    }
    
    ZHAR_THROW_TYPE("Invalid types for calculation", "Невалидни типове за пресмятане");
}

void test_basic_exceptions() {
    std::cout << "Testing basic enhanced exceptions...\n";
    
    try {
        ZHAR_FRAME_GUARD("test_basic_exceptions");
        
        // Test division by zero with stack trace
        calculate_expression(ZharValue{10L}, ZharValue{5L}, ZharValue{0L});
        
        assert(false); // Should not reach here
    } catch (const ZharEnhancedException& e) {
        std::cout << "✓ Caught enhanced exception:\n";
        std::cout << "  Type: " << e.error_code() << "\n";
        std::cout << "  Message: " << e.bulgarian_message() << "\n";
        std::cout << "  Stack depth: " << e.stack_trace().depth() << "\n";
        assert(e.stack_trace().depth() >= 2); // Should have multiple frames
    }
    
    std::cout << "  ✓ Basic exceptions test passed!\n";
}

void test_stack_trace_details() {
    std::cout << "Testing detailed stack traces...\n";
    
    try {
        ZHAR_FRAME_GUARD("test_stack_trace_details");
        
        ZharValue a{100L};
        ZharValue b{20L};
        ZharValue c{0L};
        
        ZHAR_ADD_LOCAL_VAR("input_a", a);
        ZHAR_ADD_LOCAL_VAR("input_b", b);
        ZHAR_ADD_LOCAL_VAR("input_c", c);
        
        auto result = calculate_expression(a, b, c);
        
        assert(false); // Should not reach here
    } catch (const ZharEnhancedException& e) {
        std::cout << "✓ Caught exception with detailed trace:\n";
        
        std::string full_report = e.full_error_report(true);
        std::cout << full_report << std::endl;
        
        // Verify stack trace has expected functions
        const auto& frames = e.stack_trace().frames();
        bool has_test_func = false;
        bool has_calc_func = false;
        bool has_divide_func = false;
        
        for (const auto& frame : frames) {
            if (frame.function_name == "test_stack_trace_details") has_test_func = true;
            if (frame.function_name == "calculate_expression") has_calc_func = true;
            if (frame.function_name == "divide_numbers") has_divide_func = true;
        }
        
        assert(has_test_func);
        assert(has_calc_func);
        assert(has_divide_func);
    }
    
    std::cout << "  ✓ Stack trace details test passed!\n";
}

void test_try_catch_finally() {
    std::cout << "Testing try-catch-finally mechanism...\n";
    
    bool finally_executed = false;
    bool exception_caught = false;
    
    ZHAR_TRY_CATCH_FINALLY(
        // Try block
        [&]() {
            ZHAR_FRAME_GUARD("try_block");
            ZHAR_THROW_RUNTIME("Test exception", "Тестова грешка");
        },
        // Catch block  
        [&](const ZharEnhancedException& e) {
            exception_caught = true;
            std::cout << "  ✓ Caught in catch block: " << e.bulgarian_message() << "\n";
        },
        // Finally block
        [&]() {
            finally_executed = true;
            std::cout << "  ✓ Finally block executed\n";
        }
    );
    
    assert(exception_caught);
    assert(finally_executed);
    
    std::cout << "  ✓ Try-catch-finally test passed!\n";
}

void test_exception_types() {
    std::cout << "Testing different exception types...\n";
    
    // Test Type Exception
    try {
        ZHAR_FRAME_GUARD("test_exception_types");
        ZHAR_THROW_TYPE("Wrong type provided", "Предоставен е грешен тип");
    } catch (const ZharTypeException& e) {
        assert(e.error_code() == "TYPE");
        std::cout << "  ✓ Type exception: " << e.bulgarian_message() << "\n";
    }
    
    // Test Index Exception
    try {
        ZHAR_FRAME_GUARD("test_exception_types");
        ZHAR_THROW_INDEX("Array index out of bounds", "Индексът на масива е извън границите");
    } catch (const ZharIndexException& e) {
        assert(e.error_code() == "INDEX");
        std::cout << "  ✓ Index exception: " << e.bulgarian_message() << "\n";
    }
    
    // Test Key Exception
    try {
        ZHAR_FRAME_GUARD("test_exception_types");
        ZHAR_THROW_KEY("Key not found in dictionary", "Ключът не е намерен в речника");
    } catch (const ZharKeyException& e) {
        assert(e.error_code() == "KEY");
        std::cout << "  ✓ Key exception: " << e.bulgarian_message() << "\n";
    }
    
    std::cout << "  ✓ Exception types test passed!\n";
}

void test_local_variables_capture() {
    std::cout << "Testing local variables capture...\n";
    
    try {
        ZHAR_FRAME_GUARD("test_local_variables_capture");
        
        std::string name = "Георги";
        long age = 30;
        double salary = 2500.50;
        bool is_active = true;
        
        ZHAR_ADD_LOCAL_VAR("name", ZharValue{name});
        ZHAR_ADD_LOCAL_VAR("age", ZharValue{age});
        ZHAR_ADD_LOCAL_VAR("salary", ZharValue{salary});
        ZHAR_ADD_LOCAL_VAR("is_active", ZharValue{is_active});
        
        // Cause an exception
        divide_numbers(ZharValue{100L}, ZharValue{0L});
        
    } catch (const ZharEnhancedException& e) {
        std::string report = e.full_error_report(true);
        
        // Check that local variables are included in the report
        assert(report.find("name") != std::string::npos);
        assert(report.find("Георги") != std::string::npos);
        assert(report.find("age") != std::string::npos);
        assert(report.find("30") != std::string::npos);
        assert(report.find("salary") != std::string::npos);
        assert(report.find("is_active") != std::string::npos);
        
        std::cout << "  ✓ Local variables captured in stack trace\n";
    }
    
    std::cout << "  ✓ Local variables capture test passed!\n";
}

void test_nested_function_calls() {
    std::cout << "Testing nested function calls...\n";
    
    auto level3 = [](long x) {
        ZHAR_NESTED_FRAME_GUARD("level3");
        ZHAR_ADD_LOCAL_VAR("x", ZharValue{x});
        
        if (x < 0) {
            ZHAR_THROW_RUNTIME("Negative value not allowed", "Отрицателната стойност не е позволена");
        }
        return x * 2;
    };
    
    auto level2 = [&level3](long x) {
        ZHAR_NESTED_FRAME_GUARD("level2");
        ZHAR_ADD_LOCAL_VAR("input_x", ZharValue{x});
        
        long result = level3(x - 10);
        ZHAR_ADD_LOCAL_VAR("level3_result", ZharValue{result});
        return result + 5;
    };
    
    auto level1 = [&level2](long x) {
        ZHAR_NESTED_FRAME_GUARD("level1");
        ZHAR_ADD_LOCAL_VAR("original_x", ZharValue{x});
        
        return level2(x / 2);
    };
    
    try {
        ZHAR_FRAME_GUARD("test_nested_function_calls");
        ZHAR_ADD_LOCAL_VAR("test_input", ZharValue{5L});
        
        level1(5L); // Will cause: 5/2=2, 2-10=-8, negative error
        
    } catch (const ZharEnhancedException& e) {
        const auto& frames = e.stack_trace().frames();
        std::cout << "  ✓ Nested call stack depth: " << frames.size() << "\n";
        
        // Verify all expected functions are in the stack
        bool has_test = false, has_level1 = false, has_level2 = false, has_level3 = false;
        
        for (const auto& frame : frames) {
            if (frame.function_name == "test_nested_function_calls") has_test = true;
            if (frame.function_name == "level1") has_level1 = true;
            if (frame.function_name == "level2") has_level2 = true;
            if (frame.function_name == "level3") has_level3 = true;
        }
        
        assert(has_test && has_level1 && has_level2 && has_level3);
        std::cout << "  ✓ All nested functions captured in trace\n";
    }
    
    std::cout << "  ✓ Nested function calls test passed!\n";
}

int main() {
    std::cout << "🔥 Zhar Enhanced Exception System Test Suite\n";
    std::cout << "=============================================\n\n";
    
    try {
        test_basic_exceptions();
        std::cout << std::endl;
        
        test_stack_trace_details();
        std::cout << std::endl;
        
        test_try_catch_finally();
        std::cout << std::endl;
        
        test_exception_types();
        std::cout << std::endl;
        
        test_local_variables_capture();
        std::cout << std::endl;
        
        test_nested_function_calls();
        std::cout << std::endl;
        
        std::cout << "✅ All enhanced exception tests passed!\n";
        std::cout << "🚀 Exception stack unwinding successfully implemented!\n";
        
    } catch (const std::exception& e) {
        std::cerr << "❌ Test failed: " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}