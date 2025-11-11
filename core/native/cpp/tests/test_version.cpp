/**
 * Version function tests
 */

#include <gtest/gtest.h>
#include "../zhar_cpp_core.h"
#include <cstring>

TEST(VersionTest, VersionNotNull) {
    const char* version = zhar_version();
    ASSERT_NE(version, nullptr);
}

TEST(VersionTest, VersionFormat) {
    const char* version = zhar_version();
    // Should be in format "X.Y.Z"
    ASSERT_GE(strlen(version), 5); // At least "2.0.0"
    EXPECT_EQ(version[0], '2');
    EXPECT_EQ(version[1], '.');
}

TEST(VersionTest, VersionConsistent) {
    const char* v1 = zhar_version();
    const char* v2 = zhar_version();
    EXPECT_STREQ(v1, v2);
}

