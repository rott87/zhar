# -*- coding: utf-8 -*-
# ЖАР C++ Kernels - Modern CMake Build System
cmake_minimum_required(VERSION 3.12)
project(ZharCppKernels VERSION 2.0.0 LANGUAGES CXX)

# C++ стандарт
set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Build type
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

# Compiler flags
set(CMAKE_CXX_FLAGS_RELEASE "-O3 -DNDEBUG -march=native")
set(CMAKE_CXX_FLAGS_DEBUG "-O0 -g -DDEBUG")

# Platform detection
if(WIN32)
    set(LIBRARY_OUTPUT_NAME "libzhar_cpp_kernels.dll")
elseif(APPLE)
    set(LIBRARY_OUTPUT_NAME "libzhar_cpp_kernels.dylib")
else()
    set(LIBRARY_OUTPUT_NAME "libzhar_cpp_kernels.so")
endif()

# Find packages
find_package(OpenMP)
if(OpenMP_CXX_FOUND)
    message(STATUS "OpenMP found")
else()
    message(WARNING "OpenMP not found - performance will be reduced")
endif()

# Source files
set(SOURCES
    kernels.cpp
    zhar_safe_kernels.cpp
)

# Headers
set(HEADERS
    zhar_kernels.h
    zhar_memory.hpp
)

# Create shared library
add_library(zhar_cpp_kernels SHARED ${SOURCES})

# Include directories  
target_include_directories(zhar_cpp_kernels PRIVATE .)

# Compiler-specific options
if(MSVC)
    target_compile_options(zhar_cpp_kernels PRIVATE
        /W4 /WX        # Warnings
        /EHsc          # Exception handling
        /permissive-   # Standards compliance
    )
    if(OpenMP_CXX_FOUND)
        target_compile_options(zhar_cpp_kernels PRIVATE /openmp)
    endif()
else()
    target_compile_options(zhar_cpp_kernels PRIVATE
        -Wall -Wextra -Wpedantic -Werror
        -fPIC
        -fvisibility=hidden
    )
    if(OpenMP_CXX_FOUND)
        target_compile_options(zhar_cpp_kernels PRIVATE -fopenmp)
        target_link_libraries(zhar_cpp_kernels PRIVATE OpenMP::OpenMP_CXX)
    endif()
endif()

# Set output name
set_target_properties(zhar_cpp_kernels PROPERTIES
    OUTPUT_NAME zhar_cpp_kernels
    VERSION ${PROJECT_VERSION}
    SOVERSION ${PROJECT_VERSION_MAJOR}
)

# Debug variant
if(CMAKE_BUILD_TYPE STREQUAL "Debug")
    target_compile_options(zhar_cpp_kernels PRIVATE
        -fsanitize=address -fno-omit-frame-pointer
    )
    target_link_options(zhar_cpp_kernels PRIVATE
        -fsanitize=address
    )
    set_target_properties(zhar_cpp_kernels PROPERTIES
        OUTPUT_NAME zhar_cpp_kernels_debug
    )
endif()

# Installation
include(GNUInstallDirs)

install(TARGETS zhar_cpp_kernels
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
)

install(FILES ${HEADERS}
    DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/zhar
)

# Testing
enable_testing()

# Simple test executable
add_executable(zhar_test_runner
    ../../../test_cpp_stability.py  # Symbolic link или copy
)

# Custom test target
add_custom_target(run_tests
    COMMAND python3 ${CMAKE_SOURCE_DIR}/../../../test_cpp_stability.py
    DEPENDS zhar_cpp_kernels
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}/../../..
    COMMENT "Running ЖАР C++ stability tests"
)

# Benchmarks
add_custom_target(benchmark
    COMMAND python3 -c "
import time, numpy as np
import sys; sys.path.append('${CMAKE_SOURCE_DIR}/../../..')
from core.native.ffi import *
print('🏁 ЖАР C++ Kernels Benchmark')
sizes = [128, 256, 512, 1024]
for size in sizes:
    A = np.random.rand(size, size).astype(np.float32)
    B = np.random.rand(size, size).astype(np.float32)
    start = time.time()
    C = matmul_f32(A, B)
    elapsed = time.time() - start
    gflops = (2.0 * size**3) / (elapsed * 1e9)
    print(f'{size}x{size}: {elapsed:.4f}s ({gflops:.2f} GFLOPS)')
"
    DEPENDS zhar_cpp_kernels
    COMMENT "Running performance benchmarks"
)

# Package configuration
set(CPACK_PACKAGE_NAME "ZharCppKernels")
set(CPACK_PACKAGE_VERSION ${PROJECT_VERSION})
set(CPACK_PACKAGE_DESCRIPTION "ЖАР C++ Mathematical Kernels Library")
set(CPACK_PACKAGE_VENDOR "ЖАР Team")

include(CPack)