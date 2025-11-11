cmake_minimum_required(VERSION 3.15)
project(ZharCppCore VERSION 2.0.0 LANGUAGES CXX)

# C++ standard
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Build options
option(ZHAR_ENABLE_OPENMP "Enable OpenMP parallelization" ON)
option(ZHAR_ENABLE_TESTS "Build GoogleTest tests" ON)
option(ZHAR_ENABLE_SANITIZERS "Enable AddressSanitizer/UndefinedBehaviorSanitizer/ThreadSanitizer" OFF)
option(ZHAR_ENABLE_FUZZING "Enable libFuzzer fuzzing targets" OFF)
option(ZHAR_ENABLE_BENCHMARKS "Enable Google Benchmark" OFF)
option(ZHAR_ENABLE_PROPERTY_TESTS "Enable property-based tests (RapidCheck)" OFF)

# Default build type
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()

# Compiler flags - default optimizations
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -Wall -Wextra -Wpedantic")
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fPIC -fvisibility=hidden")

# Release optimizations
set(CMAKE_CXX_FLAGS_RELEASE "-O3 -march=native -DNDEBUG")
set(CMAKE_CXX_FLAGS_DEBUG "-g -O0 -DDEBUG")

# OpenMP support
if(ZHAR_ENABLE_OPENMP)
    find_package(OpenMP)
    if(OpenMP_CXX_FOUND)
        message(STATUS "OpenMP found: ${OpenMP_CXX_VERSION}")
        set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${OpenMP_CXX_FLAGS}")
    else()
        message(WARNING "OpenMP not found - parallelization disabled")
    endif()
endif()

# Sanitizers
if(ZHAR_ENABLE_SANITIZERS AND CMAKE_BUILD_TYPE STREQUAL "Debug")
    if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fsanitize=address,undefined,thread")
        set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fno-omit-frame-pointer")
        set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -fsanitize=address,undefined,thread")
        message(STATUS "Sanitizers enabled: ASan, UBSan, TSan")
    else()
        message(WARNING "Sanitizers only supported with GCC/Clang")
    endif()
endif()

# Fuzzing (libFuzzer)
if(ZHAR_ENABLE_FUZZING)
    if(CMAKE_CXX_COMPILER_ID MATCHES "Clang")
        set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fsanitize=fuzzer,address,undefined")
        set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -fsanitize=fuzzer,address,undefined")
        message(STATUS "libFuzzer enabled")
    else()
        message(WARNING "libFuzzer only supported with Clang")
        set(ZHAR_ENABLE_FUZZING OFF)
    endif()
endif()

# Source files
set(ZHAR_CORE_SOURCES
    zhar_cpp_core.cpp
    # Frontend (will be implemented)
    # frontend/lexer/token.cpp
    # frontend/parser/parser.cpp
    # Semantics (will be implemented)
    # semantics/resolver/resolver.cpp
    # semantics/typecheck/typechecker.cpp
    # IR (will be implemented)
    # ir/zir/zir.cpp
    # Backend (will be implemented)
    # backend/vm/vm.cpp
    # FFI (will be implemented)
    # ffi/c_abi.cpp
    # ffi/cpp_api.cpp
)

# Create shared library libzhar_cpp_core
add_library(zhar_cpp_core SHARED ${ZHAR_CORE_SOURCES})

# Set library properties
set_target_properties(zhar_cpp_core PROPERTIES
    OUTPUT_NAME "zhar_cpp_core"
    VERSION ${PROJECT_VERSION}
    SOVERSION 2
    CXX_VISIBILITY_PRESET hidden
    VISIBILITY_INLINES_HIDDEN ON
    POSITION_INDEPENDENT_CODE ON
)

# Link OpenMP if enabled
if(ZHAR_ENABLE_OPENMP AND OpenMP_CXX_FOUND)
    target_link_libraries(zhar_cpp_core PUBLIC OpenMP::OpenMP_CXX)
endif()

# Link math library on Unix
if(UNIX AND NOT APPLE)
    target_link_libraries(zhar_cpp_core PRIVATE m)
endif()

# Install rules
install(TARGETS zhar_cpp_core
    LIBRARY DESTINATION lib
    ARCHIVE DESTINATION lib
    RUNTIME DESTINATION bin
)

install(FILES zhar_cpp_core.h
    DESTINATION include
)

# GoogleTest tests
if(ZHAR_ENABLE_TESTS)
    enable_testing()
    
    # Find or fetch GoogleTest
    include(FetchContent)
    FetchContent_Declare(
        googletest
        GIT_REPOSITORY https://github.com/google/googletest.git
        GIT_TAG v1.14.0
    )
    
    # For Windows: Prevent overriding the parent project's compiler/linker settings
    set(gtest_force_shared_crt ON CACHE BOOL "" FORCE)
    FetchContent_MakeAvailable(googletest)
    
    # Unit tests
    add_executable(zhar_unit_tests
        tests/unit/test_lexer.cpp
        tests/unit/test_parser.cpp
        tests/unit/test_typechecker.cpp
        tests/unit/test_vm.cpp
        tests/unit/test_zir.cpp
        tests/test_vectors.cpp
        tests/test_version.cpp
    )
    
    target_include_directories(zhar_unit_tests
        PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}
        ${CMAKE_CURRENT_SOURCE_DIR}/..
    )
    
    target_link_libraries(zhar_unit_tests
        PRIVATE
        zhar_cpp_core
        GTest::gtest
        GTest::gtest_main
    )
    
    # Add tests to CTest
    add_test(NAME UnitTests COMMAND zhar_unit_tests)
    
    # Property-based tests (RapidCheck)
    if(ZHAR_ENABLE_PROPERTY_TESTS)
        find_package(RapidCheck QUIET)
        if(RapidCheck_FOUND)
            add_executable(zhar_property_tests
                tests/property/test_lexer_property.cpp
                tests/property/test_parser_property.cpp
            )
            
            target_include_directories(zhar_property_tests
                PRIVATE
                ${CMAKE_CURRENT_SOURCE_DIR}
            )
            
            target_link_libraries(zhar_property_tests
                PRIVATE
                zhar_cpp_core
                RapidCheck::rapidcheck
            )
            
            add_test(NAME PropertyTests COMMAND zhar_property_tests)
        else()
            message(WARNING "RapidCheck not found - property tests disabled")
        endif()
    endif()
endif()

# Fuzz targets (libFuzzer)
if(ZHAR_ENABLE_FUZZING)
    add_executable(fuzz_compile_to_zir
        fuzz_targets/fuzz_compile_to_zir.cpp
    )
    
    target_include_directories(fuzz_compile_to_zir
        PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}
    )
    
    target_link_libraries(fuzz_compile_to_zir
        PRIVATE
        zhar_cpp_core
    )
    
    add_executable(fuzz_exec
        fuzz_targets/fuzz_exec.cpp
    )
    
    target_include_directories(fuzz_exec
        PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}
    )
    
    target_link_libraries(fuzz_exec
        PRIVATE
        zhar_cpp_core
    )
endif()

# Google Benchmark
if(ZHAR_ENABLE_BENCHMARKS)
    include(FetchContent)
    FetchContent_Declare(
        benchmark
        GIT_REPOSITORY https://github.com/google/benchmark.git
        GIT_TAG v1.8.3
    )
    FetchContent_MakeAvailable(benchmark)
    
    add_executable(zhar_benchmarks
        tests/bench/bench_lexer.cpp
        tests/bench/bench_parser.cpp
        tests/bench/bench_vm.cpp
    )
    
    target_include_directories(zhar_benchmarks
        PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}
    )
    
    target_link_libraries(zhar_benchmarks
        PRIVATE
        zhar_cpp_core
        benchmark::benchmark
        benchmark::benchmark_main
    )
endif()

# Print configuration summary
message(STATUS "")
message(STATUS "=== Zhar C++ Core v2 Configuration ===")
message(STATUS "Build type: ${CMAKE_BUILD_TYPE}")
message(STATUS "C++ standard: ${CMAKE_CXX_STANDARD}")
message(STATUS "OpenMP: ${ZHAR_ENABLE_OPENMP}")
message(STATUS "Tests: ${ZHAR_ENABLE_TESTS}")
message(STATUS "Sanitizers: ${ZHAR_ENABLE_SANITIZERS}")
message(STATUS "Fuzzing: ${ZHAR_ENABLE_FUZZING}")
message(STATUS "Benchmarks: ${ZHAR_ENABLE_BENCHMARKS}")
message(STATUS "Property tests: ${ZHAR_ENABLE_PROPERTY_TESTS}")
message(STATUS "======================================")
message(STATUS "")
