/**
 * Unit tests for Safety Wrappers
 */

#include <gtest/gtest.h>
#include "../../memory/safety_wrappers.h"

using namespace zhar::memory;

TEST(SafetyWrappersTest, NonNullBasic) {
    int* ptr = new int(42);
    NonNull<int> non_null(ptr);
    
    ASSERT_EQ(non_null.get(), ptr);
    ASSERT_EQ(*non_null, 42);
    ASSERT_EQ(non_null.get()[0], 42);
    
    delete ptr;
}

TEST(SafetyWrappersTest, NonNullThrowsOnNull) {
    EXPECT_THROW({
        NonNull<int> non_null(nullptr);
    }, std::invalid_argument);
}

TEST(SafetyWrappersTest, SpanBasic) {
    int arr[10] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9};
    Span<int> span(arr, 10);
    
    ASSERT_EQ(span.size(), 10);
    ASSERT_FALSE(span.empty());
    ASSERT_EQ(span[0], 0);
    ASSERT_EQ(span[9], 9);
}

TEST(SafetyWrappersTest, SpanBoundsCheck) {
    int arr[10];
    Span<int> span(arr, 10);
    
    EXPECT_NO_THROW(span[0]);
    EXPECT_NO_THROW(span[9]);
    EXPECT_THROW(span[10], std::out_of_range);
    EXPECT_THROW(span.at(10), std::out_of_range);
}

TEST(SafetyWrappersTest, SpanAtAccessor) {
    int arr[5] = {10, 20, 30, 40, 50};
    Span<int> span(arr, 5);
    
    ASSERT_EQ(span.at(0), 10);
    ASSERT_EQ(span.at(4), 50);
    EXPECT_THROW(span.at(5), std::out_of_range);
}

TEST(SafetyWrappersTest, SpanSubspan) {
    int arr[10] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9};
    Span<int> span(arr, 10);
    
    auto subspan = span.subspan(2, 5);
    ASSERT_EQ(subspan.size(), 5);
    ASSERT_EQ(subspan[0], 2);
    ASSERT_EQ(subspan[4], 6);
}

TEST(SafetyWrappersTest, SpanSubspanOutOfBounds) {
    int arr[10];
    Span<int> span(arr, 10);
    
    EXPECT_THROW(span.subspan(5, 10), std::out_of_range); // offset + count > size
    EXPECT_THROW(span.subspan(15, 1), std::out_of_range); // offset > size
}

TEST(SafetyWrappersTest, SpanIterator) {
    int arr[5] = {1, 2, 3, 4, 5};
    Span<int> span(arr, 5);
    
    int sum = 0;
    for (int val : span) {
        sum += val;
    }
    ASSERT_EQ(sum, 15);
}

TEST(SafetyWrappersTest, HandleBasic) {
    void* raw_handle = reinterpret_cast<void*>(0x1234);
    Handle<void*> handle(raw_handle);
    
    ASSERT_TRUE(handle.is_valid());
    ASSERT_TRUE(handle);
    ASSERT_EQ(handle.get(), raw_handle);
}

TEST(SafetyWrappersTest, HandleInvalid) {
    Handle<void*> handle;
    
    ASSERT_FALSE(handle.is_valid());
    ASSERT_FALSE(handle);
    ASSERT_EQ(handle.get(), nullptr);
}

TEST(SafetyWrappersTest, HandleReset) {
    void* raw_handle = reinterpret_cast<void*>(0x1234);
    Handle<void*> handle(raw_handle);
    
    ASSERT_TRUE(handle.is_valid());
    handle.reset();
    ASSERT_FALSE(handle.is_valid());
}

TEST(SafetyWrappersTest, HandleComparison) {
    void* raw_handle1 = reinterpret_cast<void*>(0x1234);
    void* raw_handle2 = reinterpret_cast<void*>(0x5678);
    
    Handle<void*> handle1(raw_handle1);
    Handle<void*> handle2(raw_handle2);
    Handle<void*> handle3 = handle1;
    
    ASSERT_NE(handle1, handle2);
    ASSERT_EQ(handle1, handle3);
}

TEST(SafetyWrappersTest, HandleIntType) {
    Handle<int> handle(42);
    
    ASSERT_TRUE(handle.is_valid());
    ASSERT_EQ(handle.get(), 42);
    
    handle.reset();
    ASSERT_FALSE(handle.is_valid());
    ASSERT_EQ(handle.get(), 0);
}

