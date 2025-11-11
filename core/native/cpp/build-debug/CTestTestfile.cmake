# CMake generated Testfile for 
# Source directory: /home/Ghost/Z/zhar/core/native/cpp
# Build directory: /home/Ghost/Z/zhar/core/native/cpp/build-debug
# 
# This file includes the relevant testing commands required for 
# testing this directory and lists subdirectories to be tested as well.
add_test(V3Tests "/home/Ghost/Z/zhar/core/native/cpp/build-debug/zhar_v3_tests")
set_tests_properties(V3Tests PROPERTIES  _BACKTRACE_TRIPLES "/home/Ghost/Z/zhar/core/native/cpp/CMakeLists.txt;219;add_test;/home/Ghost/Z/zhar/core/native/cpp/CMakeLists.txt;0;")
add_test(UnitTests "/home/Ghost/Z/zhar/core/native/cpp/build-debug/zhar_unit_tests")
set_tests_properties(UnitTests PROPERTIES  _BACKTRACE_TRIPLES "/home/Ghost/Z/zhar/core/native/cpp/CMakeLists.txt;223;add_test;/home/Ghost/Z/zhar/core/native/cpp/CMakeLists.txt;0;")
subdirs("_deps/googletest-build")
