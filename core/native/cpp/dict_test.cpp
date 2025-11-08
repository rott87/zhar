#include "zhar_dict_enhanced.h"
#include <iostream>
#include <chrono>
#include <random>
#include <cassert>

using namespace zhar;

void test_basic_operations() {
    std::cout << "Testing basic dictionary operations...\n";
    
    ZharDictEnhanced dict;
    
    // Test insertion
    dict.insert("име", ZharValue{"Петър"});
    dict.insert("възраст", ZharValue{25L});
    dict.insert("град", ZharValue{"София"});
    dict.insert("професия", ZharValue{"програмист"});
    
    std::cout << "  Dictionary size: " << dict.size() << std::endl;
    assert(dict.size() == 4);
    
    // Test lookup
    auto name = dict.find("име");
    assert(name != nullptr);
    assert(std::get<std::string>(*name) == "Петър");
    
    auto age = dict.find("възраст");
    assert(age != nullptr);
    assert(std::get<long>(*age) == 25L);
    
    // Test non-existent key
    auto missing = dict.find("липсва");
    assert(missing == nullptr);
    
    // Test operator[]
    dict["нов_ключ"] = ZharValue{"нова_стойност"};
    assert(dict.size() == 5);
    assert(std::get<std::string>(dict["нов_ключ"]) == "нова_стойност");
    
    // Test contains
    assert(dict.contains("име"));
    assert(!dict.contains("липсва"));
    
    std::cout << "  ✓ Basic operations passed!\n";
}

void test_robin_hood_hashing() {
    std::cout << "Testing Robin Hood hashing performance...\n";
    
    ZharDictEnhanced dict(8);  // Small initial size to force collisions
    
    // Insert many items to test collision handling
    std::vector<std::string> keys;
    for (int i = 0; i < 100; ++i) {
        std::string key = "ключ_" + std::to_string(i);
        keys.push_back(key);
        dict.insert(key, ZharValue{static_cast<long>(i * i)});
    }
    
    std::cout << "  Inserted 100 items\n";
    assert(dict.size() == 100);
    
    // Verify all items can be found
    for (int i = 0; i < 100; ++i) {
        std::string key = "ключ_" + std::to_string(i);
        auto value = dict.find(key);
        if (value == nullptr) {
            std::cout << "  ERROR: Cannot find key: " << key << std::endl;
            std::cout << "  Dictionary size: " << dict.size() << std::endl;
            auto stats = dict.get_performance_stats();
            std::cout << "  Capacity: " << stats.capacity << std::endl;
            std::cout << "  Load factor: " << stats.load_factor << std::endl;
            assert(false);
        }
        assert(std::get<long>(*value) == static_cast<long>(i * i));
    }
    
    // Check performance stats
    auto stats = dict.get_performance_stats();
    std::cout << "  Performance Stats:\n";
    std::cout << "    Lookups: " << stats.lookup_count << std::endl;
    std::cout << "    Collisions: " << stats.collision_count << std::endl;
    std::cout << "    Average distance: " << stats.avg_distance << std::endl;
    std::cout << "    Load factor: " << stats.load_factor << std::endl;
    std::cout << "    Capacity: " << stats.capacity << std::endl;
    
    std::cout << "  ✓ Robin Hood hashing test passed!\n";
}

void test_resize_operations() {
    std::cout << "Testing automatic resizing...\n";
    
    ZharDictEnhanced dict(4);  // Very small initial capacity
    
    // Insert enough items to trigger multiple resizes
    for (int i = 0; i < 50; ++i) {
        std::string key = "тест_" + std::to_string(i);
        dict.insert(key, ZharValue{static_cast<double>(i * 1.5)});
    }
    
    std::cout << "  Final size: " << dict.size() << std::endl;
    std::cout << "  Final capacity: " << dict.get_performance_stats().capacity << std::endl;
    assert(dict.size() == 50);
    
    // Verify all items are still accessible after resizing
    for (int i = 0; i < 50; ++i) {
        std::string key = "тест_" + std::to_string(i);
        auto value = dict.find(key);
        assert(value != nullptr);
        assert(std::abs(std::get<double>(*value) - (i * 1.5)) < 1e-9);
    }
    
    std::cout << "  ✓ Resize operations test passed!\n";
}

void test_removal_operations() {
    std::cout << "Testing removal operations...\n";
    
    ZharDictEnhanced dict;
    
    // Insert test data
    for (int i = 0; i < 20; ++i) {
        std::string key = "елемент_" + std::to_string(i);
        dict.insert(key, ZharValue{static_cast<long>(i)});
    }
    
    size_t initial_size = dict.size();
    assert(initial_size == 20);
    
    // Remove some elements
    for (int i = 0; i < 10; i += 2) {  // Remove even numbers
        std::string key = "елемент_" + std::to_string(i);
        bool removed = dict.erase(key);
        assert(removed);
        assert(!dict.contains(key));
    }
    
    assert(dict.size() == initial_size - 5);  // 5 elements removed
    
    // Verify remaining elements
    for (int i = 1; i < 20; i += 2) {  // Check odd numbers
        std::string key = "елемент_" + std::to_string(i);
        assert(dict.contains(key));
        auto value = dict.find(key);
        assert(value != nullptr);
        assert(std::get<long>(*value) == static_cast<long>(i));
    }
    
    // Test removal of non-existent key
    bool removed = dict.erase("липсващ_ключ");
    assert(!removed);
    
    std::cout << "  ✓ Removal operations test passed!\n";
}

void test_cyrillic_keys() {
    std::cout << "Testing Cyrillic key support...\n";
    
    ZharDictEnhanced dict;
    
    // Test with various Cyrillic keys
    dict.insert("българско_име", ZharValue{"Георги"});
    dict.insert("руско_име", ZharValue{"Владимир"});
    dict.insert("сръбско_име", ZharValue{"Милош"});
    dict.insert("македонско_име", ZharValue{"Александар"});
    
    // Special Bulgarian characters
    dict.insert("ъглен", ZharValue{"carbon"});
    dict.insert("югозападен", ZharValue{"southwest"});
    dict.insert("щастие", ZharValue{"happiness"});
    
    std::cout << "  Testing Cyrillic lookups:\n";
    auto bg_name = dict.find("българско_име");
    assert(bg_name != nullptr);
    std::cout << "    " << "българско_име: " << std::get<std::string>(*bg_name) << std::endl;
    
    auto carbon = dict.find("ъглен");
    assert(carbon != nullptr);
    std::cout << "    " << "ъглен: " << std::get<std::string>(*carbon) << std::endl;
    
    auto happiness = dict.find("щастие");
    assert(happiness != nullptr);
    std::cout << "    " << "щастие: " << std::get<std::string>(*happiness) << std::endl;
    
    std::cout << "  ✓ Cyrillic keys test passed!\n";
}

void benchmark_performance() {
    std::cout << "\n=== Performance Benchmark ===\n";
    
    const size_t num_items = 10000;
    const size_t num_lookups = 50000;
    
    ZharDictEnhanced dict;
    
    // Benchmark insertion
    auto start = std::chrono::high_resolution_clock::now();
    
    for (size_t i = 0; i < num_items; ++i) {
        std::string key = "benchmark_key_" + std::to_string(i);
        dict.insert(key, ZharValue{static_cast<long>(i)});
    }
    
    auto end = std::chrono::high_resolution_clock::now();
    auto insert_time = std::chrono::duration_cast<std::chrono::microseconds>(end - start);
    
    std::cout << "Insertion of " << num_items << " items: " 
              << insert_time.count() << " μs" << std::endl;
    std::cout << "Average per insertion: " 
              << static_cast<double>(insert_time.count()) / num_items << " μs" << std::endl;
    
    // Benchmark lookups
    std::random_device rd;
    std::mt19937 gen(rd());
    std::uniform_int_distribution<> dis(0, num_items - 1);
    
    start = std::chrono::high_resolution_clock::now();
    
    for (size_t i = 0; i < num_lookups; ++i) {
        size_t random_id = dis(gen);
        std::string key = "benchmark_key_" + std::to_string(random_id);
        auto value = dict.find(key);
        assert(value != nullptr);  // Should always find it
    }
    
    end = std::chrono::high_resolution_clock::now();
    auto lookup_time = std::chrono::duration_cast<std::chrono::microseconds>(end - start);
    
    std::cout << "Lookups of " << num_lookups << " items: " 
              << lookup_time.count() << " μs" << std::endl;
    std::cout << "Average per lookup: " 
              << static_cast<double>(lookup_time.count()) / num_lookups << " μs" << std::endl;
    
    // Final performance stats
    auto stats = dict.get_performance_stats();
    std::cout << "\nFinal Performance Statistics:\n";
    std::cout << "  Total lookups: " << stats.lookup_count << std::endl;
    std::cout << "  Total collisions: " << stats.collision_count << std::endl;
    std::cout << "  Collision rate: " << 
                 (static_cast<double>(stats.collision_count) / stats.lookup_count * 100) << "%" << std::endl;
    std::cout << "  Average probe distance: " << stats.avg_distance << std::endl;
    std::cout << "  Load factor: " << stats.load_factor << std::endl;
    std::cout << "  Final capacity: " << stats.capacity << std::endl;
}

int main() {
    std::cout << "🔧 Zhar Enhanced Dictionary Test Suite\n";
    std::cout << "======================================\n\n";
    
    try {
        test_basic_operations();
        std::cout << std::endl;
        
        test_robin_hood_hashing();
        std::cout << std::endl;
        
        test_resize_operations();
        std::cout << std::endl;
        
        test_removal_operations();
        std::cout << std::endl;
        
        test_cyrillic_keys();
        std::cout << std::endl;
        
        benchmark_performance();
        
        std::cout << "\n✅ All enhanced dictionary tests passed!\n";
        std::cout << "🚀 Dictionary improvements successfully implemented!\n";
        
    } catch (const std::exception& e) {
        std::cerr << "❌ Test failed: " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}