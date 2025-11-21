# CMake generated Testfile for 
# Source directory: /home/ghost/zhar/core/native/cpp
# Build directory: /home/ghost/zhar/core/native/cpp/build_test
# 
# This file includes the relevant testing commands required for 
# testing this directory and lists subdirectories to be tested as well.
add_test(UnitTests "/home/ghost/zhar/core/native/cpp/build_test/zhar_unit_tests")
set_tests_properties(UnitTests PROPERTIES  _BACKTRACE_TRIPLES "/home/ghost/zhar/core/native/cpp/CMakeLists.txt;608;add_test;/home/ghost/zhar/core/native/cpp/CMakeLists.txt;0;")
add_test(GoldenTests "/home/ghost/zhar/core/native/cpp/build_test/zhar_golden_tests")
set_tests_properties(GoldenTests PROPERTIES  _BACKTRACE_TRIPLES "/home/ghost/zhar/core/native/cpp/CMakeLists.txt;650;add_test;/home/ghost/zhar/core/native/cpp/CMakeLists.txt;0;")
subdirs("_deps/fmt-build")
subdirs("examples")
subdirs("_deps/googletest-build")
