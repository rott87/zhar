/**
 * GoogleTest tests for vector operations
 */

#include <gtest/gtest.h>
#include "../zhar_cpp_core.h"
#include <vector>
#include <numeric>
#include <random>
#include <algorithm>
#include <chrono>

// Test version function
TEST(VersionTest, VersionString) {
    const char* version = zhar_version();
    ASSERT_NE(version, nullptr);
    EXPECT_STREQ(version, "2.0.0");
}

// Test vector sum i64
class VectorSumI64Test : public ::testing::Test {
protected:
    void SetUp() override {
        // Small test data
        small_data = {1, 2, 3, 4, 5};
        
        // Large test data
        large_data.resize(100000);
        std::iota(large_data.begin(), large_data.end(), 1);
    }
    
    std::vector<int64_t> small_data;
    std::vector<int64_t> large_data;
};

TEST_F(VectorSumI64Test, SmallArray) {
    int64_t result = zhar_vector_sum_i64(small_data.data(), small_data.size());
    EXPECT_EQ(result, 15); // 1+2+3+4+5
}

TEST_F(VectorSumI64Test, LargeArray) {
    int64_t expected = std::accumulate(large_data.begin(), large_data.end(), int64_t(0));
    int64_t result = zhar_vector_sum_i64(large_data.data(), large_data.size());
    EXPECT_EQ(result, expected);
}

TEST_F(VectorSumI64Test, EmptyArray) {
    int64_t result = zhar_vector_sum_i64(nullptr, 0);
    EXPECT_EQ(result, 0);
}

TEST_F(VectorSumI64Test, NullPointer) {
    int64_t result = zhar_vector_sum_i64(nullptr, 10);
    EXPECT_EQ(result, 0);
}

// Test vector sum f64
class VectorSumF64Test : public ::testing::Test {
protected:
    void SetUp() override {
        small_data = {1.5, 2.5, 3.5, 4.5, 5.5};
        large_data.resize(100000);
        std::iota(large_data.begin(), large_data.end(), 1.0);
    }
    
    std::vector<double> small_data;
    std::vector<double> large_data;
};

TEST_F(VectorSumF64Test, SmallArray) {
    double result = zhar_vector_sum_f64(small_data.data(), small_data.size());
    EXPECT_DOUBLE_EQ(result, 17.5); // 1.5+2.5+3.5+4.5+5.5
}

TEST_F(VectorSumF64Test, LargeArray) {
    double expected = std::accumulate(large_data.begin(), large_data.end(), 0.0);
    double result = zhar_vector_sum_f64(large_data.data(), large_data.size());
    EXPECT_NEAR(result, expected, 1e-9);
}

TEST_F(VectorSumF64Test, EmptyArray) {
    double result = zhar_vector_sum_f64(nullptr, 0);
    EXPECT_DOUBLE_EQ(result, 0.0);
}

// Test vector dot product i64
class VectorDotI64Test : public ::testing::Test {
protected:
    void SetUp() override {
        a = {1, 2, 3, 4, 5};
        b = {2, 3, 4, 5, 6};
        // Expected: 1*2 + 2*3 + 3*4 + 4*5 + 5*6 = 2+6+12+20+30 = 70
    }
    
    std::vector<int64_t> a, b;
};

TEST_F(VectorDotI64Test, Basic) {
    int64_t result = zhar_vector_dot_i64(a.data(), b.data(), a.size());
    EXPECT_EQ(result, 70);
}

TEST_F(VectorDotI64Test, ZeroVectors) {
    std::vector<int64_t> zeros(5, 0);
    int64_t result = zhar_vector_dot_i64(zeros.data(), zeros.data(), zeros.size());
    EXPECT_EQ(result, 0);
}

TEST_F(VectorDotI64Test, LargeVectors) {
    std::vector<int64_t> large_a(10000, 1);
    std::vector<int64_t> large_b(10000, 2);
    int64_t result = zhar_vector_dot_i64(large_a.data(), large_b.data(), large_a.size());
    EXPECT_EQ(result, 20000);
}

TEST_F(VectorDotI64Test, NullPointers) {
    int64_t result = zhar_vector_dot_i64(nullptr, nullptr, 10);
    EXPECT_EQ(result, 0);
}

// Test vector dot product f64
class VectorDotF64Test : public ::testing::Test {
protected:
    void SetUp() override {
        a = {1.5, 2.5, 3.5};
        b = {2.0, 3.0, 4.0};
        // Expected: 1.5*2.0 + 2.5*3.0 + 3.5*4.0 = 3.0 + 7.5 + 14.0 = 24.5
    }
    
    std::vector<double> a, b;
};

TEST_F(VectorDotF64Test, Basic) {
    double result = zhar_vector_dot_f64(a.data(), b.data(), a.size());
    EXPECT_NEAR(result, 24.5, 1e-9);
}

TEST_F(VectorDotF64Test, LargeVectors) {
    std::vector<double> large_a(10000, 1.5);
    std::vector<double> large_b(10000, 2.0);
    double result = zhar_vector_dot_f64(large_a.data(), large_b.data(), large_a.size());
    EXPECT_NEAR(result, 30000.0, 1e-9);
}

// Test vector add i64 (in-place)
class VectorAddI64Test : public ::testing::Test {
protected:
    void SetUp() override {
        a = {1, 2, 3, 4, 5};
        b = {10, 20, 30, 40, 50};
        expected = {11, 22, 33, 44, 55};
    }
    
    std::vector<int64_t> a, b, expected;
};

TEST_F(VectorAddI64Test, InPlace) {
    int result = zhar_vector_add_i64(a.data(), b.data(), a.size());
    EXPECT_EQ(result, 0);
    EXPECT_EQ(a, expected);
}

TEST_F(VectorAddI64Test, NullPointers) {
    int result = zhar_vector_add_i64(nullptr, b.data(), 5);
    EXPECT_EQ(result, -1);
    
    result = zhar_vector_add_i64(a.data(), nullptr, 5);
    EXPECT_EQ(result, -1);
}

TEST_F(VectorAddI64Test, EmptyArray) {
    int result = zhar_vector_add_i64(a.data(), b.data(), 0);
    EXPECT_EQ(result, -1);
}

// Test vector add f64 (in-place)
class VectorAddF64Test : public ::testing::Test {
protected:
    void SetUp() override {
        a = {1.5, 2.5, 3.5};
        b = {0.5, 1.5, 2.5};
        expected = {2.0, 4.0, 6.0};
    }
    
    std::vector<double> a, b, expected;
};

TEST_F(VectorAddF64Test, InPlace) {
    int result = zhar_vector_add_f64(a.data(), b.data(), a.size());
    EXPECT_EQ(result, 0);
    for (size_t i = 0; i < a.size(); ++i) {
        EXPECT_NEAR(a[i], expected[i], 1e-9);
    }
}

// Test vector add i64 (out-of-place)
TEST_F(VectorAddI64Test, OutOfPlace) {
    std::vector<int64_t> a = {1, 2, 3};
    std::vector<int64_t> b = {10, 20, 30};
    std::vector<int64_t> out(3);
    
    int result = zhar_vector_add_i64_out(a.data(), b.data(), out.data(), a.size());
    EXPECT_EQ(result, 0);
    EXPECT_EQ(out[0], 11);
    EXPECT_EQ(out[1], 22);
    EXPECT_EQ(out[2], 33);
}

TEST_F(VectorAddI64Test, OutOfPlaceNullPointers) {
    std::vector<int64_t> a(5), b(5), out(5);
    int result = zhar_vector_add_i64_out(nullptr, b.data(), out.data(), 5);
    EXPECT_EQ(result, -1);
    
    result = zhar_vector_add_i64_out(a.data(), nullptr, out.data(), 5);
    EXPECT_EQ(result, -1);
    
    result = zhar_vector_add_i64_out(a.data(), b.data(), nullptr, 5);
    EXPECT_EQ(result, -1);
}

// Test vector add f64 (out-of-place)
TEST_F(VectorAddF64Test, OutOfPlace) {
    std::vector<double> a = {1.5, 2.5, 3.5};
    std::vector<double> b = {0.5, 1.5, 2.5};
    std::vector<double> out(3);
    
    int result = zhar_vector_add_f64_out(a.data(), b.data(), out.data(), a.size());
    EXPECT_EQ(result, 0);
    EXPECT_NEAR(out[0], 2.0, 1e-9);
    EXPECT_NEAR(out[1], 4.0, 1e-9);
    EXPECT_NEAR(out[2], 6.0, 1e-9);
}

// Performance test (optional, can be disabled)
TEST(PerformanceTest, LargeVectorSumI64) {
    const size_t size = 1000000;
    std::vector<int64_t> data(size, 1);
    
    auto start = std::chrono::high_resolution_clock::now();
    int64_t result = zhar_vector_sum_i64(data.data(), data.size());
    auto end = std::chrono::high_resolution_clock::now();
    
    EXPECT_EQ(result, static_cast<int64_t>(size));
    
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end - start);
    // Should complete in reasonable time (< 100ms for 1M elements)
    EXPECT_LT(duration.count(), 100);
}

