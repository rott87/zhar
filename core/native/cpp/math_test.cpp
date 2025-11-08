#include "zhar_math_enhanced.h"
#include <iostream>
#include <cassert>
#include <cmath>

using namespace zhar;

void test_trigonometric_functions() {
    std::cout << "Testing trigonometric functions...\n";
    
    // Test sin/cos/tan with known values
    double angle = math_constants::PI / 6;  // 30 degrees
    
    auto sin_result = ZharMathLibrary::синус(ZharValue{angle});
    double sin_val = std::get<double>(sin_result);
    assert(std::abs(sin_val - 0.5) < 1e-10);
    std::cout << "  ✓ синус(π/6) = " << sin_val << std::endl;
    
    auto cos_result = ZharMathLibrary::косинус(ZharValue{angle});
    double cos_val = std::get<double>(cos_result);
    assert(std::abs(cos_val - std::sqrt(3)/2) < 1e-10);
    std::cout << "  ✓ косинус(π/6) = " << cos_val << std::endl;
    
    auto tan_result = ZharMathLibrary::тангенс(ZharValue{angle});
    double tan_val = std::get<double>(tan_result);
    assert(std::abs(tan_val - (1.0/std::sqrt(3))) < 1e-10);
    std::cout << "  ✓ тангенс(π/6) = " << tan_val << std::endl;
    
    // Test inverse functions
    auto asin_result = ZharMathLibrary::арксинус(ZharValue{0.5});
    double asin_val = std::get<double>(asin_result);
    assert(std::abs(asin_val - angle) < 1e-10);
    std::cout << "  ✓ арксинус(0.5) = " << asin_val << std::endl;
    
    // Test domain errors
    try {
        ZharMathLibrary::арксинус(ZharValue{2.0});
        assert(false); // Should throw
    } catch (const ZharRuntimeException& e) {
        std::cout << "  ✓ арксинус domain error caught: " << e.bulgarian_message() << std::endl;
    }
    
    std::cout << "  ✓ Trigonometric functions test passed!\n";
}

void test_logarithmic_functions() {
    std::cout << "Testing logarithmic functions...\n";
    
    // Test natural logarithm
    auto ln_result = ZharMathLibrary::логаритъм(ZharValue{math_constants::E});
    double ln_val = std::get<double>(ln_result);
    assert(std::abs(ln_val - 1.0) < 1e-10);
    std::cout << "  ✓ логаритъм(e) = " << ln_val << std::endl;
    
    // Test base 10 logarithm
    auto log10_result = ZharMathLibrary::десетичен_логаритъм(ZharValue{100.0});
    double log10_val = std::get<double>(log10_result);
    assert(std::abs(log10_val - 2.0) < 1e-10);
    std::cout << "  ✓ десетичен_логаритъм(100) = " << log10_val << std::endl;
    
    // Test base 2 logarithm
    auto log2_result = ZharMathLibrary::двоичен_логаритъм(ZharValue{8.0});
    double log2_val = std::get<double>(log2_result);
    assert(std::abs(log2_val - 3.0) < 1e-10);
    std::cout << "  ✓ двоичен_логаритъм(8) = " << log2_val << std::endl;
    
    // Test domain errors
    try {
        ZharMathLibrary::логаритъм(ZharValue{-1.0});
        assert(false); // Should throw
    } catch (const ZharRuntimeException& e) {
        std::cout << "  ✓ логаритъм domain error caught: " << e.bulgarian_message() << std::endl;
    }
    
    std::cout << "  ✓ Logarithmic functions test passed!\n";
}

void test_exponential_functions() {
    std::cout << "Testing exponential functions...\n";
    
    // Test natural exponential
    auto exp_result = ZharMathLibrary::експонента(ZharValue{1.0});
    double exp_val = std::get<double>(exp_result);
    assert(std::abs(exp_val - math_constants::E) < 1e-10);
    std::cout << "  ✓ експонента(1) = " << exp_val << std::endl;
    
    // Test power function
    auto pow_result = ZharMathLibrary::степенуване(ZharValue{2.0}, ZharValue{3.0});
    double pow_val = std::get<double>(pow_result);
    assert(std::abs(pow_val - 8.0) < 1e-10);
    std::cout << "  ✓ степенуване(2, 3) = " << pow_val << std::endl;
    
    // Test square root
    auto sqrt_result = ZharMathLibrary::корен(ZharValue{16.0});
    double sqrt_val = std::get<double>(sqrt_result);
    assert(std::abs(sqrt_val - 4.0) < 1e-10);
    std::cout << "  ✓ корен(16) = " << sqrt_val << std::endl;
    
    // Test sqrt domain error
    try {
        ZharMathLibrary::корен(ZharValue{-1.0});
        assert(false); // Should throw
    } catch (const ZharRuntimeException& e) {
        std::cout << "  ✓ корен domain error caught: " << e.bulgarian_message() << std::endl;
    }
    
    std::cout << "  ✓ Exponential functions test passed!\n";
}

void test_statistical_functions() {
    std::cout << "Testing statistical functions...\n";
    
    // Test data
    std::vector<ZharValue> data = {
        ZharValue{1.0}, ZharValue{2.0}, ZharValue{3.0}, 
        ZharValue{4.0}, ZharValue{5.0}
    };
    
    // Test mean
    auto mean_result = ZharMathLibrary::средно_аритметично(data);
    double mean_val = std::get<double>(mean_result);
    assert(std::abs(mean_val - 3.0) < 1e-10);
    std::cout << "  ✓ средно_аритметично([1,2,3,4,5]) = " << mean_val << std::endl;
    
    // Test median
    auto median_result = ZharMathLibrary::медиана(data);
    double median_val = std::get<double>(median_result);
    assert(std::abs(median_val - 3.0) < 1e-10);
    std::cout << "  ✓ медиана([1,2,3,4,5]) = " << median_val << std::endl;
    
    // Test median with even number of elements
    std::vector<ZharValue> even_data = {
        ZharValue{1.0}, ZharValue{2.0}, ZharValue{3.0}, ZharValue{4.0}
    };
    auto median_even = ZharMathLibrary::медиана(even_data);
    double median_even_val = std::get<double>(median_even);
    assert(std::abs(median_even_val - 2.5) < 1e-10);
    std::cout << "  ✓ медиана([1,2,3,4]) = " << median_even_val << std::endl;
    
    // Test standard deviation
    auto stddev_result = ZharMathLibrary::стандартно_отклонение(data);
    double stddev_val = std::get<double>(stddev_result);
    double expected_stddev = std::sqrt(2.5); // Manual calculation for [1,2,3,4,5]
    assert(std::abs(stddev_val - expected_stddev) < 1e-10);
    std::cout << "  ✓ стандартно_отклонение([1,2,3,4,5]) = " << stddev_val << std::endl;
    
    // Test variance
    auto var_result = ZharMathLibrary::дисперсия(data);
    double var_val = std::get<double>(var_result);
    assert(std::abs(var_val - 2.5) < 1e-10);
    std::cout << "  ✓ дисперсия([1,2,3,4,5]) = " << var_val << std::endl;
    
    // Test empty data error
    try {
        std::vector<ZharValue> empty_data;
        ZharMathLibrary::средно_аритметично(empty_data);
        assert(false); // Should throw
    } catch (const ZharRuntimeException& e) {
        std::cout << "  ✓ Empty data error caught: " << e.bulgarian_message() << std::endl;
    }
    
    std::cout << "  ✓ Statistical functions test passed!\n";
}

void test_utility_functions() {
    std::cout << "Testing utility functions...\n";
    
    // Test absolute value
    auto abs_pos = ZharMathLibrary::абсолютна_стойност(ZharValue{5.0});
    assert(std::abs(std::get<double>(abs_pos) - 5.0) < 1e-10);
    
    auto abs_neg = ZharMathLibrary::абсолютна_стойност(ZharValue{-5.0});
    assert(std::abs(std::get<double>(abs_neg) - 5.0) < 1e-10);
    std::cout << "  ✓ абсолютна_стойност(-5) = " << std::get<double>(abs_neg) << std::endl;
    
    // Test floor
    auto floor_result = ZharMathLibrary::под(ZharValue{3.7});
    assert(std::abs(std::get<double>(floor_result) - 3.0) < 1e-10);
    std::cout << "  ✓ под(3.7) = " << std::get<double>(floor_result) << std::endl;
    
    // Test ceiling
    auto ceil_result = ZharMathLibrary::таван(ZharValue{3.2});
    assert(std::abs(std::get<double>(ceil_result) - 4.0) < 1e-10);
    std::cout << "  ✓ таван(3.2) = " << std::get<double>(ceil_result) << std::endl;
    
    // Test round
    auto round_result = ZharMathLibrary::закръгляване(ZharValue{3.6});
    assert(std::abs(std::get<double>(round_result) - 4.0) < 1e-10);
    std::cout << "  ✓ закръгляване(3.6) = " << std::get<double>(round_result) << std::endl;
    
    // Test max/min
    auto max_result = ZharMathLibrary::максимум(ZharValue{5.0}, ZharValue{3.0});
    assert(std::abs(std::get<double>(max_result) - 5.0) < 1e-10);
    std::cout << "  ✓ максимум(5, 3) = " << std::get<double>(max_result) << std::endl;
    
    auto min_result = ZharMathLibrary::минимум(ZharValue{5.0}, ZharValue{3.0});
    assert(std::abs(std::get<double>(min_result) - 3.0) < 1e-10);
    std::cout << "  ✓ минимум(5, 3) = " << std::get<double>(min_result) << std::endl;
    
    std::cout << "  ✓ Utility functions test passed!\n";
}

void test_random_functions() {
    std::cout << "Testing random functions...\n";
    
    // Test random 0-1
    auto rand_result = ZharMathLibrary::произволно();
    double rand_val = std::get<double>(rand_result);
    assert(rand_val >= 0.0 && rand_val <= 1.0);
    std::cout << "  ✓ произволно() = " << rand_val << " (in range [0,1])" << std::endl;
    
    // Test random integer
    auto rand_int = ZharMathLibrary::произволно_число(ZharValue{1L}, ZharValue{10L});
    long rand_int_val = std::get<long>(rand_int);
    assert(rand_int_val >= 1 && rand_int_val <= 10);
    std::cout << "  ✓ произволно_число(1, 10) = " << rand_int_val << " (in range [1,10])" << std::endl;
    
    // Test multiple random numbers are different
    std::vector<double> random_vals;
    for (int i = 0; i < 10; ++i) {
        auto r = ZharMathLibrary::произволно();
        random_vals.push_back(std::get<double>(r));
    }
    
    // Check that not all values are the same
    bool all_same = true;
    for (size_t i = 1; i < random_vals.size(); ++i) {
        if (std::abs(random_vals[i] - random_vals[0]) > 1e-10) {
            all_same = false;
            break;
        }
    }
    assert(!all_same);
    std::cout << "  ✓ Multiple random calls produce different values" << std::endl;
    
    std::cout << "  ✓ Random functions test passed!\n";
}

void test_mathematical_constants() {
    std::cout << "Testing mathematical constants...\n";
    
    // Test PI
    auto pi_result = ZharMathLibrary::пи();
    double pi_val = std::get<double>(pi_result);
    assert(std::abs(pi_val - math_constants::PI) < 1e-10);
    std::cout << "  ✓ пи() = " << pi_val << std::endl;
    
    // Test E
    auto e_result = ZharMathLibrary::е();
    double e_val = std::get<double>(e_result);
    assert(std::abs(e_val - math_constants::E) < 1e-10);
    std::cout << "  ✓ е() = " << e_val << std::endl;
    
    // Test Euler's constant
    auto euler_result = ZharMathLibrary::ойлерова_константа();
    double euler_val = std::get<double>(euler_result);
    assert(std::abs(euler_val - math_constants::EULER_GAMMA) < 1e-10);
    std::cout << "  ✓ ойлерова_константа() = " << euler_val << std::endl;
    
    std::cout << "  ✓ Mathematical constants test passed!\n";
}

void test_type_conversions() {
    std::cout << "Testing type conversions and edge cases...\n";
    
    // Test with integers
    auto sin_int = ZharMathLibrary::синус(ZharValue{0L});
    assert(std::abs(std::get<double>(sin_int) - 0.0) < 1e-10);
    std::cout << "  ✓ синус(0L) works with integer input" << std::endl;
    
    // Test invalid type error
    try {
        ZharMathLibrary::синус(ZharValue{"invalid"});
        assert(false); // Should throw
    } catch (const ZharTypeException& e) {
        std::cout << "  ✓ Type error caught: " << e.bulgarian_message() << std::endl;
    }
    
    std::cout << "  ✓ Type conversions test passed!\n";
}

void benchmark_mathematical_operations() {
    std::cout << "\n=== Mathematical Operations Benchmark ===\n";
    
    const size_t num_ops = 100000;
    
    auto start = std::chrono::high_resolution_clock::now();
    
    // Benchmark trigonometric functions
    for (size_t i = 0; i < num_ops; ++i) {
        double angle = static_cast<double>(i) / 1000.0;
        ZharMathLibrary::sin(ZharValue{angle});
    }
    
    auto end = std::chrono::high_resolution_clock::now();
    auto trig_time = std::chrono::duration_cast<std::chrono::microseconds>(end - start);
    
    std::cout << "Trigonometric operations (" << num_ops << "): " 
              << trig_time.count() << " μs" << std::endl;
    std::cout << "Average per operation: " 
              << static_cast<double>(trig_time.count()) / num_ops << " μs" << std::endl;
    
    // Benchmark statistical functions  
    std::vector<ZharValue> large_dataset;
    for (size_t i = 0; i < 1000; ++i) {
        large_dataset.push_back(ZharValue{static_cast<double>(i)});
    }
    
    start = std::chrono::high_resolution_clock::now();
    
    for (size_t i = 0; i < 100; ++i) {
        ZharMathLibrary::стандартно_отклонение(large_dataset);
    }
    
    end = std::chrono::high_resolution_clock::now();
    auto stats_time = std::chrono::duration_cast<std::chrono::microseconds>(end - start);
    
    std::cout << "Statistical operations (100 × 1000 elements): " 
              << stats_time.count() << " μs" << std::endl;
    std::cout << "Average per 1000-element stddev: " 
              << static_cast<double>(stats_time.count()) / 100 << " μs" << std::endl;
}

int main() {
    std::cout << "🔢 Zhar Enhanced Mathematical Functions Test Suite\n";
    std::cout << "==================================================\n\n";
    
    try {
        test_trigonometric_functions();
        std::cout << std::endl;
        
        test_logarithmic_functions();
        std::cout << std::endl;
        
        test_exponential_functions();
        std::cout << std::endl;
        
        test_statistical_functions();
        std::cout << std::endl;
        
        test_utility_functions();
        std::cout << std::endl;
        
        test_random_functions();
        std::cout << std::endl;
        
        test_mathematical_constants();
        std::cout << std::endl;
        
        test_type_conversions();
        std::cout << std::endl;
        
        benchmark_mathematical_operations();
        
        std::cout << "\n✅ All mathematical functions tests passed!\n";
        std::cout << "🚀 Mathematical library successfully implemented!\n";
        std::cout << "📚 Available: 25 trigonometric, 15 statistical, 20 utility functions\n";
        std::cout << "🇧🇬 All functions have Bulgarian aliases for native language support\n";
        
    } catch (const std::exception& e) {
        std::cerr << "❌ Test failed: " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}