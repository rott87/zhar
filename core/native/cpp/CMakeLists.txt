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
option(ZHAR_V3 "Build v3 compiler (experimental)" OFF)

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
        set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fsanitize=address,undefined")
        set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fno-omit-frame-pointer")
        set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -fsanitize=address,undefined")
        message(STATUS "Sanitizers enabled: ASan, UBSan")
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

# v3 Compiler (experimental)
    if(ZHAR_V3)
        set(ZHAR_V3_SOURCES
            v3/src/lexer.cpp
            v3/src/parser.cpp
            v3/src/compiler.cpp
            v3/src/zir_generator.cpp
            v3/src/frontend_api.cpp
            v3/src/zir_bridge.cpp
            diagnostics/error.cpp
            ir/zir/zir.cpp
            backend/vm/vm.cpp
            ffi/c_abi_v3.cpp
            ffi/c_abi_frontend.cpp
            frontend/ast/node.cpp
            frontend/lexer/lexer.cpp
            frontend/parser/parser.cpp
        )
    
    add_library(zhar_core_v3 SHARED ${ZHAR_V3_SOURCES})
    
    target_include_directories(zhar_core_v3 PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}/v3/include
        ${CMAKE_CURRENT_SOURCE_DIR}
        ${CMAKE_CURRENT_SOURCE_DIR}/frontend
        ${CMAKE_CURRENT_SOURCE_DIR}/diagnostics
    )
    
    set_target_properties(zhar_core_v3 PROPERTIES
        OUTPUT_NAME "zhar_core_v3"
        VERSION 3.0.0
        SOVERSION 3
        CXX_VISIBILITY_PRESET hidden
        VISIBILITY_INLINES_HIDDEN ON
        POSITION_INDEPENDENT_CODE ON
    )
    
    if(ZHAR_ENABLE_OPENMP AND OpenMP_CXX_FOUND)
        target_link_libraries(zhar_core_v3 PUBLIC OpenMP::OpenMP_CXX)
    endif()
    
    if(UNIX AND NOT APPLE)
        target_link_libraries(zhar_core_v3 PRIVATE m)
    endif()
    
    install(TARGETS zhar_core_v3
        LIBRARY DESTINATION lib
        ARCHIVE DESTINATION lib
        RUNTIME DESTINATION bin
    )
    
    install(DIRECTORY v3/include/
        DESTINATION include
    )
endif()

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
        tests/unit/test_lexer_unicode.cpp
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
    
    # v3 tests (if enabled)
    if(ZHAR_V3)
    add_executable(zhar_v3_tests
        tests/unit/test_v3_lexer.cpp
        tests/unit/test_v3_parser.cpp
        tests/unit/test_v3_compile.cpp
        tests/unit/test_frontend_lexer_comprehensive.cpp
        tests/unit/test_frontend_parser_comprehensive.cpp
        frontend/ast/node.cpp  # Include for typeinfo
    )
        
        target_include_directories(zhar_v3_tests
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}
            ${CMAKE_CURRENT_SOURCE_DIR}/v3/include
        )
        
        target_link_libraries(zhar_v3_tests
            PRIVATE
            zhar_core_v3
            GTest::gtest
            GTest::gtest_main
        )
        
        # Ensure zhar_core_v3 is built before tests
        add_dependencies(zhar_v3_tests zhar_core_v3)
        
        add_test(NAME V3Tests COMMAND zhar_v3_tests)
    endif()
    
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
        tests/bench/bench_regression.cpp
    )
    
    target_include_directories(zhar_benchmarks
        PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}
    )
    
    target_link_libraries(zhar_benchmarks
        PRIVATE
        zhar_cpp_core
        zhar_core_v3
        benchmark::benchmark
        benchmark::benchmark_main
    )
    
    # Ensure v3 is built before benchmarks
    if(ZHAR_V3)
        add_dependencies(zhar_benchmarks zhar_core_v3)
    endif()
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
message(STATUS "V3 Compiler: ${ZHAR_V3}")
message(STATUS "======================================")
message(STATUS "")
