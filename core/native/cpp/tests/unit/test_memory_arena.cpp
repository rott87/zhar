/**
 * Unit tests for Arena Allocator
 */

#include <gtest/gtest.h>
#include "../../memory/arena.h"

using namespace zhar::memory;

class ArenaTest : public ::testing::Test {
protected:
    void SetUp() override {
        arena = std::make_unique<Arena>();
    }
    
    void TearDown() override {
        arena.reset();
    }
    
    std::unique_ptr<Arena> arena;
};

TEST_F(ArenaTest, BasicAllocation) {
    void* ptr = arena->allocate(100);
    ASSERT_NE(ptr, nullptr);
}

TEST_F(ArenaTest, MultipleAllocations) {
    void* ptr1 = arena->allocate(100);
    void* ptr2 = arena->allocate(200);
    void* ptr3 = arena->allocate(50);
    
    ASSERT_NE(ptr1, nullptr);
    ASSERT_NE(ptr2, nullptr);
    ASSERT_NE(ptr3, nullptr);
    
    // Pointers should be different
    ASSERT_NE(ptr1, ptr2);
    ASSERT_NE(ptr2, ptr3);
    ASSERT_NE(ptr1, ptr3);
}

TEST_F(ArenaTest, ObjectAllocation) {
    struct TestStruct {
        int x;
        double y;
        TestStruct(int x_val, double y_val) : x(x_val), y(y_val) {}
    };
    
    auto* obj = arena->allocate<TestStruct>(42, 3.14);
    ASSERT_NE(obj, nullptr);
    ASSERT_EQ(obj->x, 42);
    ASSERT_DOUBLE_EQ(obj->y, 3.14);
}

TEST_F(ArenaTest, Alignment) {
    // Allocate with different alignments
    void* ptr1 = arena->allocate(1, 1);
    void* ptr2 = arena->allocate(1, 8);
    void* ptr3 = arena->allocate(1, 16);
    
    ASSERT_NE(ptr1, nullptr);
    ASSERT_NE(ptr2, nullptr);
    ASSERT_NE(ptr3, nullptr);
    
    // Check alignment
    ASSERT_EQ(reinterpret_cast<uintptr_t>(ptr2) % 8, 0);
    ASSERT_EQ(reinterpret_cast<uintptr_t>(ptr3) % 16, 0);
}

TEST_F(ArenaTest, Reset) {
    void* ptr1 = arena->allocate(100);
    size_t blocks_before = arena->blocks_count();
    
    arena->reset();
    
    size_t blocks_after = arena->blocks_count();
    ASSERT_EQ(blocks_after, 0);
    ASSERT_EQ(arena->bytes_allocated(), 0);
}

TEST_F(ArenaTest, MoveSemantics) {
    void* ptr1 = arena->allocate(100);
    size_t bytes_before = arena->bytes_allocated();
    
    Arena moved_arena = std::move(*arena);
    ASSERT_EQ(moved_arena.bytes_allocated(), bytes_before);
    ASSERT_EQ(arena->bytes_allocated(), 0);
}







