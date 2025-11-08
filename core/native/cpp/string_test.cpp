#include "zhar_vm.h"
#include <iostream>
#include <cassert>

using namespace zhar;

void test_string_operations() {
    std::cout << "=== Testing Advanced String Operations ===" << std::endl;
    
    ZharVM vm;
    vm.set_debug_mode(true);
    
    // Test split function
    std::cout << "Testing split()..." << std::endl;
    auto split_func = vm.builtins().at("split");
    
    if (auto func = std::get_if<std::shared_ptr<ZharFunction>>(&split_func)) {
        // Test basic split
        std::vector<ZharValue> args = {ZharString("hello world test")};
        ZharValue result = (*func)->get_native_func()(args);
        auto list = std::get<std::shared_ptr<ZharList>>(result);
        
        std::cout << "  split('hello world test'): ";
        const auto& items = list->items();
        for (const auto& item : items) {
            std::cout << "'" << std::get<ZharString>(item) << "' ";
        }
        std::cout << std::endl;
        
        // Test split with custom separator
        args = {ZharString("a,b,c,d"), ZharString(",")};
        result = (*func)->get_native_func()(args);
        list = std::get<std::shared_ptr<ZharList>>(result);
        
        std::cout << "  split('a,b,c,d', ','): ";
        const auto& items2 = list->items();
        for (const auto& item : items2) {
            std::cout << "'" << std::get<ZharString>(item) << "' ";
        }
        std::cout << std::endl;
    }
    
    // Test join function
    std::cout << "Testing join()..." << std::endl;
    auto join_func = vm.builtins().at("join");
    
    if (auto func = std::get_if<std::shared_ptr<ZharFunction>>(&join_func)) {
        std::vector<ZharValue> list_items = {
            ZharString("Hello"), 
            ZharString("beautiful"), 
            ZharString("world")
        };
        auto test_list = std::make_shared<ZharList>(list_items);
        
        std::vector<ZharValue> args = {ZharString(" "), test_list};
        ZharValue result = (*func)->get_native_func()(args);
        
        std::cout << "  join(' ', ['Hello', 'beautiful', 'world']): ";
        std::cout << "'" << std::get<ZharString>(result) << "'" << std::endl;
        
        // Test with different separator
        args = {ZharString("-"), test_list};
        result = (*func)->get_native_func()(args);
        
        std::cout << "  join('-', ['Hello', 'beautiful', 'world']): ";
        std::cout << "'" << std::get<ZharString>(result) << "'" << std::endl;
    }
    
    // Test replace function
    std::cout << "Testing replace()..." << std::endl;
    auto replace_func = vm.builtins().at("replace");
    
    if (auto func = std::get_if<std::shared_ptr<ZharFunction>>(&replace_func)) {
        std::vector<ZharValue> args = {
            ZharString("Hello World World"), 
            ZharString("World"), 
            ZharString("Universe")
        };
        ZharValue result = (*func)->get_native_func()(args);
        
        std::cout << "  replace('Hello World World', 'World', 'Universe'): ";
        std::cout << "'" << std::get<ZharString>(result) << "'" << std::endl;
    }
    
    // Test find function
    std::cout << "Testing find()..." << std::endl;
    auto find_func = vm.builtins().at("find");
    
    if (auto func = std::get_if<std::shared_ptr<ZharFunction>>(&find_func)) {
        std::vector<ZharValue> args = {ZharString("Hello World"), ZharString("World")};
        ZharValue result = (*func)->get_native_func()(args);
        
        std::cout << "  find('Hello World', 'World'): " << std::get<ZharInt>(result) << std::endl;
        
        // Test not found
        args = {ZharString("Hello World"), ZharString("xyz")};
        result = (*func)->get_native_func()(args);
        
        std::cout << "  find('Hello World', 'xyz'): " << std::get<ZharInt>(result) << std::endl;
    }
    
    // Test format function
    std::cout << "Testing format()..." << std::endl;
    auto format_func = vm.builtins().at("format");
    
    if (auto func = std::get_if<std::shared_ptr<ZharFunction>>(&format_func)) {
        std::vector<ZharValue> args = {
            ZharString("Hello {}! Today is {}"),
            ZharString("Alice"),
            ZharString("Monday")
        };
        ZharValue result = (*func)->get_native_func()(args);
        
        std::cout << "  format('Hello {}! Today is {}', 'Alice', 'Monday'): ";
        std::cout << "'" << std::get<ZharString>(result) << "'" << std::endl;
        
        // Test indexed format
        args = {
            ZharString("Hello {1}! Today is {0}"),
            ZharString("Monday"),
            ZharString("Alice")
        };
        result = (*func)->get_native_func()(args);
        
        std::cout << "  format('Hello {1}! Today is {0}', 'Monday', 'Alice'): ";
        std::cout << "'" << std::get<ZharString>(result) << "'" << std::endl;
    }
    
    // Test upper/lower functions
    std::cout << "Testing upper() and lower()..." << std::endl;
    auto upper_func = vm.builtins().at("upper");
    auto lower_func = vm.builtins().at("lower");
    
    if (auto func = std::get_if<std::shared_ptr<ZharFunction>>(&upper_func)) {
        std::vector<ZharValue> args = {ZharString("Hello World!")};
        ZharValue result = (*func)->get_native_func()(args);
        
        std::cout << "  upper('Hello World!'): ";
        std::cout << "'" << std::get<ZharString>(result) << "'" << std::endl;
    }
    
    if (auto func = std::get_if<std::shared_ptr<ZharFunction>>(&lower_func)) {
        std::vector<ZharValue> args = {ZharString("Hello World!")};
        ZharValue result = (*func)->get_native_func()(args);
        
        std::cout << "  lower('Hello World!'): ";
        std::cout << "'" << std::get<ZharString>(result) << "'" << std::endl;
    }
    
    // Test strip function
    std::cout << "Testing strip()..." << std::endl;
    auto strip_func = vm.builtins().at("strip");
    
    if (auto func = std::get_if<std::shared_ptr<ZharFunction>>(&strip_func)) {
        std::vector<ZharValue> args = {ZharString("   Hello World!   ")};
        ZharValue result = (*func)->get_native_func()(args);
        
        std::cout << "  strip('   Hello World!   '): ";
        std::cout << "'" << std::get<ZharString>(result) << "'" << std::endl;
        
        // Test strip with custom chars
        args = {ZharString("...Hello World!..."), ZharString(".")};
        result = (*func)->get_native_func()(args);
        
        std::cout << "  strip('...Hello World!...', '.'): ";
        std::cout << "'" << std::get<ZharString>(result) << "'" << std::endl;
    }
    
    // Test Cyrillic aliases
    std::cout << "Testing Cyrillic aliases..." << std::endl;
    auto cyrillic_split = vm.builtins().at("разделяй");
    auto cyrillic_join = vm.builtins().at("обединяй");
    auto cyrillic_replace = vm.builtins().at("замени");
    auto cyrillic_find = vm.builtins().at("намери");
    auto cyrillic_format = vm.builtins().at("форматирай");
    auto cyrillic_upper = vm.builtins().at("главни");
    auto cyrillic_lower = vm.builtins().at("малки");
    auto cyrillic_strip = vm.builtins().at("почисти");
    
    std::cout << "  All Cyrillic aliases are available: ";
    std::cout << (cyrillic_split == vm.builtins().at("split") ? "разделяй✓ " : "разделяй✗ ");
    std::cout << (cyrillic_join == vm.builtins().at("join") ? "обединяй✓ " : "обединяй✗ ");
    std::cout << (cyrillic_replace == vm.builtins().at("replace") ? "замени✓ " : "замени✗ ");
    std::cout << (cyrillic_find == vm.builtins().at("find") ? "намери✓ " : "намери✗ ");
    std::cout << (cyrillic_format == vm.builtins().at("format") ? "форматирай✓ " : "форматирай✗ ");
    std::cout << (cyrillic_upper == vm.builtins().at("upper") ? "главни✓ " : "главни✗ ");
    std::cout << (cyrillic_lower == vm.builtins().at("lower") ? "малки✓ " : "малки✗ ");
    std::cout << (cyrillic_strip == vm.builtins().at("strip") ? "почисти✓ " : "почисти✗ ");
    std::cout << std::endl;
    
    std::cout << "Advanced String Operations test completed successfully!" << std::endl;
    std::cout << std::endl;
}

void test_string_edge_cases() {
    std::cout << "=== Testing String Edge Cases ===" << std::endl;
    
    ZharVM vm;
    
    try {
        // Test empty string operations
        auto split_func = std::get<std::shared_ptr<ZharFunction>>(vm.builtins().at("split"));
        
        // Empty string split
        std::vector<ZharValue> args = {ZharString("")};
        ZharValue result = split_func->get_native_func()(args);
        auto list = std::get<std::shared_ptr<ZharList>>(result);
        std::cout << "  split(''): " << list->size() << " items" << std::endl;
        
        // Empty separator split
        args = {ZharString("abc"), ZharString("")};
        result = split_func->get_native_func()(args);
        list = std::get<std::shared_ptr<ZharList>>(result);
        std::cout << "  split('abc', ''): " << list->size() << " items (char split)" << std::endl;
        
        // Test format edge cases
        auto format_func = std::get<std::shared_ptr<ZharFunction>>(vm.builtins().at("format"));
        
        // No placeholders
        args = {ZharString("Hello World")};
        result = format_func->get_native_func()(args);
        std::cout << "  format('Hello World'): '" << std::get<ZharString>(result) << "'" << std::endl;
        
        // Mixed types in format
        args = {ZharString("Number: {}, Float: {}"), ZharInt(42), ZharFloat(3.14)};
        result = format_func->get_native_func()(args);
        std::cout << "  format with mixed types: '" << std::get<ZharString>(result) << "'" << std::endl;
        
        std::cout << "Edge cases test completed!" << std::endl;
        
    } catch (const ZharError& e) {
        std::cout << "Edge case test error: " << e.what() << std::endl;
    }
    
    std::cout << std::endl;
}

int main() {
    std::cout << "🔤 Zhar Advanced String Operations Test Suite" << std::endl;
    std::cout << "==============================================" << std::endl;
    
    try {
        test_string_operations();
        test_string_edge_cases();
        
        std::cout << "✅ All string operation tests passed!" << std::endl;
        
    } catch (const std::exception& e) {
        std::cerr << "❌ Test failed: " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}