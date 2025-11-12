# CMake generated Testfile for 
# Source directory: /home/Ghost/Z/zhar/core/native/cpp
# Build directory: /home/Ghost/Z/zhar/core/native/cpp/build_typechecker_test
# 
# This file includes the relevant testing commands required for 
# testing this directory and lists subdirectories to be tested as well.
add_test(UnitTests "/home/Ghost/Z/zhar/core/native/cpp/build_typechecker_test/zhar_unit_tests")
set_tests_properties(UnitTests PROPERTIES  _BACKTRACE_TRIPLES "/home/Ghost/Z/zhar/core/native/cpp/CMakeLists.txt;517;add_test;/home/Ghost/Z/zhar/core/native/cpp/CMakeLists.txt;0;")
subdirs("_deps/fmt-build")
subdirs("_deps/googletest-build")
