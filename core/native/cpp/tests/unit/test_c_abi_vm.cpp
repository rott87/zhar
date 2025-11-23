/**
 * Unit tests for C API VM (GoogleTest)
 */

#include <gtest/gtest.h>
#include "../../ffi/c_abi_vm.h"
#include <cstring>

class CAbiVMTest : public ::testing::Test {
protected:
    void SetUp() override {
        vm = zhar_vm_create();
        ASSERT_NE(vm, nullptr);
    }
    
    void TearDown() override {
        if (vm) {
            zhar_vm_destroy(vm);
        }
    }
    
    ZharVMHandle vm;
};

TEST_F(CAbiVMTest, CreateDestroy) {
    // VM should be created in SetUp
    ASSERT_NE(vm, nullptr);
    
    // Destroy should not crash
    zhar_vm_destroy(vm);
    vm = nullptr;
}

TEST_F(CAbiVMTest, EvalSimpleNumber) {
    // Simple program that returns a number
    const char* source = "нека x = 42\nвръщай x";
    
    ZharVMResult result = zhar_vm_eval_string(vm, source);
    
    // Should succeed (even if result is null for now)
    EXPECT_EQ(result.success, 1);
}

TEST_F(CAbiVMTest, EvalArithmetic) {
    // Simple arithmetic
    const char* source = "нека x = 10 + 5";
    
    ZharVMResult result = zhar_vm_eval_string(vm, source);
    
    EXPECT_EQ(result.success, 1);
}

TEST_F(CAbiVMTest, EvalInvalidSyntax) {
    // Invalid syntax
    const char* source = "нека x = =";
    
    ZharVMResult result = zhar_vm_eval_string(vm, source);
    
    // Should fail
    EXPECT_EQ(result.success, 0);
    EXPECT_NE(result.error_message, nullptr);
}

TEST_F(CAbiVMTest, SetGetGlobal) {
    // Set a global variable
    ZharValue value;
    value.type = ZHAR_VALUE_NUMBER;
    value.data.number = 42.0;
    
    int set_result = zhar_vm_set_global(vm, "test_var", &value);
    EXPECT_EQ(set_result, 1);
    
    // Get it back
    ZharValue out_value;
    int get_result = zhar_vm_get_global(vm, "test_var", &out_value);
    EXPECT_EQ(get_result, 1);
    EXPECT_EQ(out_value.type, ZHAR_VALUE_NUMBER);
    EXPECT_DOUBLE_EQ(out_value.data.number, 42.0);
}

TEST_F(CAbiVMTest, GetLastError) {
    // Trigger an error
    const char* source = "невалиден код";
    zhar_vm_eval_string(vm, source);
    
    // Get last error
    const char* error = zhar_vm_get_last_error(vm);
    // Error may be null if no error occurred, or may contain error message
    // Just check it doesn't crash
    (void)error;
}

TEST_F(CAbiVMTest, NullHandle) {
    // Test with null handle
    ZharVMResult result = zhar_vm_eval_string(nullptr, "нека x = 5");
    EXPECT_EQ(result.success, 0);
    
    const char* error = zhar_vm_get_last_error(nullptr);
    EXPECT_EQ(error, nullptr);
}








