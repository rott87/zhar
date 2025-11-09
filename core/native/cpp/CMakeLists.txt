cmake_minimum_required(VERSION 3.15)
project(ZharCore)

# Set C++ standard
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find Python
find_package(Python3 COMPONENTS Interpreter Development REQUIRED)

# Add include directories
include_directories(${Python3_INCLUDE_DIRS})
include_directories(${CMAKE_CURRENT_SOURCE_DIR})

# Compiler flags
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -Wall -Wextra -O2")
set(CMAKE_CXX_FLAGS_DEBUG "-g -O0 -DDEBUG")
set(CMAKE_CXX_FLAGS_RELEASE "-O3 -DNDEBUG -mavx2 -mavx512f -msse4.1")

# SIMD support
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    set(CMAKE_CXX_FLAGS_RELEASE "${CMAKE_CXX_FLAGS_RELEASE} -mavx2 -mavx512f -msse4.1")
endif()

# Source files
set(ZHAR_SOURCES
    zhar_types.cpp
    zhar_bytecode.cpp
    zhar_vm.cpp
    zhar_object.cpp
    zhar_python_bridge.cpp
    zhar_memory.cpp
    zhar_advanced_optimizations.cpp
    zhar_advanced_optimizations_c.cpp
)

# Create the shared library (Python extension)
add_library(zhar_core SHARED ${ZHAR_SOURCES})

# Link with Python
target_link_libraries(zhar_core ${Python3_LIBRARIES})

# Set library properties for Python extension
set_target_properties(zhar_core PROPERTIES
    PREFIX ""
    SUFFIX ".so"
    CXX_VISIBILITY_PRESET hidden
)

# Platform-specific settings
if(WIN32)
    set_target_properties(zhar_core PROPERTIES SUFFIX ".pyd")
endif()

if(APPLE)
    set_target_properties(zhar_core PROPERTIES SUFFIX ".so")
endif()

# Optional: Create standalone executable for testing
option(BUILD_STANDALONE "Build standalone test executable" ON)

if(BUILD_STANDALONE)
    add_executable(zhar_test test_main.cpp ${ZHAR_SOURCES})
    target_compile_definitions(zhar_test PRIVATE STANDALONE_BUILD)
    target_link_libraries(zhar_test ${Python3_LIBRARIES})
    
    # Link math library if needed
    if(UNIX AND NOT APPLE)
        target_link_libraries(zhar_test m)
    endif()
endif()

# Installation
install(TARGETS zhar_core
    LIBRARY DESTINATION ${CMAKE_INSTALL_PREFIX}/lib
    RUNTIME DESTINATION ${CMAKE_INSTALL_PREFIX}/bin
)

# Debug info
message(STATUS "Python3_INCLUDE_DIRS: ${Python3_INCLUDE_DIRS}")
message(STATUS "Python3_LIBRARIES: ${Python3_LIBRARIES}")
message(STATUS "Build type: ${CMAKE_BUILD_TYPE}")