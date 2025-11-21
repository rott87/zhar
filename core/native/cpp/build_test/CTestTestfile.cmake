# CMake generated Testfile for 
# Source directory: /home/ghost/zhar/core/native/cpp
# Build directory: /home/ghost/zhar/core/native/cpp/build_test
# 
# This file includes the relevant testing commands required for 
# testing this directory and lists subdirectories to be tested as well.
add_test(UnitTests "/home/ghost/zhar/core/native/cpp/build_test/zhar_unit_tests")
set_tests_properties(UnitTests PROPERTIES  _BACKTRACE_TRIPLES "/home/ghost/zhar/core/native/cpp/CMakeLists.txt;594;add_test;/home/ghost/zhar/core/native/cpp/CMakeLists.txt;0;")
subdirs("_deps/fmt-build")
subdirs("_deps/googletest-build")
