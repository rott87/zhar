/**
 * Unit tests for Reference Counting
 */

#include <gtest/gtest.h>
#include "../../memory/ref_counted.h"

using namespace zhar::memory;

class RefCountedTest : public ::testing::Test {
protected:
    class TestObject : public RefCounted {
    public:
        int value;
        TestObject(int v) : value(v) {}
    };
};

TEST_F(RefCountedTest, BasicRefCounting) {
    TestObject* obj = new TestObject(42);
    ASSERT_EQ(obj->ref_count(), 1);
    
    obj->add_ref();
    ASSERT_EQ(obj->ref_count(), 2);
    
    bool should_delete = obj->release_ref();
    ASSERT_FALSE(should_delete);
    ASSERT_EQ(obj->ref_count(), 1);
    
    should_delete = obj->release_ref();
    ASSERT_TRUE(should_delete);
    if (should_delete) {
        delete obj;
    }
}

TEST_F(RefCountedTest, RefWrapper) {
    TestObject* obj = new TestObject(42);
    ASSERT_EQ(obj->ref_count(), 1); // Initial ref count from constructor
    
    {
        Ref<TestObject> ref1(obj);
        ASSERT_EQ(obj->ref_count(), 2); // +1 from Ref constructor
        
        {
            Ref<TestObject> ref2 = ref1;
            ASSERT_EQ(obj->ref_count(), 3); // +1 from copy constructor
        }
        
        ASSERT_EQ(obj->ref_count(), 2); // -1 from ref2 destruction
    }
    
    // Object should still exist here because we have the raw pointer
    ASSERT_EQ(obj->ref_count(), 1); // -1 from ref1 destruction
    delete obj; // Manual cleanup for test
}

TEST_F(RefCountedTest, RefMoveSemantics) {
    TestObject* obj = new TestObject(42);
    
    Ref<TestObject> ref1(obj);
    ASSERT_EQ(obj->ref_count(), 2); // +1 from Ref constructor
    
    Ref<TestObject> ref2 = std::move(ref1);
    ASSERT_EQ(obj->ref_count(), 2); // Move doesn't change ref count
    ASSERT_EQ(ref1.get(), nullptr); // ref1 should be null after move
    ASSERT_EQ(ref2.get(), obj);     // ref2 should have the object
    
    ref2.reset(); // Release ref2
    ASSERT_EQ(obj->ref_count(), 1); // Back to initial
    delete obj; // Manual cleanup
}

TEST_F(RefCountedTest, RefComparison) {
    TestObject* obj1 = new TestObject(42);
    TestObject* obj2 = new TestObject(24);
    
    Ref<TestObject> ref1(obj1);
    Ref<TestObject> ref2(obj2);
    Ref<TestObject> ref3 = ref1;
    
    ASSERT_NE(ref1, ref2);
    ASSERT_EQ(ref1, ref3);
    
    delete obj1;
    delete obj2;
}

TEST_F(RefCountedTest, MakeRef) {
    auto ref = make_ref(new TestObject(42));
    ASSERT_NE(ref.get(), nullptr);
    ASSERT_EQ(ref->value, 42);
}

TEST_F(RefCountedTest, RefReset) {
    TestObject* obj1 = new TestObject(42);
    TestObject* obj2 = new TestObject(24);
    
    ASSERT_EQ(obj1->ref_count(), 1); // Initial
    ASSERT_EQ(obj2->ref_count(), 1); // Initial
    
    Ref<TestObject> ref(obj1);
    ASSERT_EQ(obj1->ref_count(), 2); // +1 from Ref constructor
    
    ref.reset(obj2);
    ASSERT_EQ(obj1->ref_count(), 1); // -1 from reset (should be deleted, but we have raw pointer)
    ASSERT_EQ(obj2->ref_count(), 2); // +1 from reset
    
    // Manual cleanup
    delete obj1;
    obj1 = nullptr;
    
    ref.reset();
    ASSERT_EQ(obj2->ref_count(), 1); // Back to initial
    delete obj2;
}

