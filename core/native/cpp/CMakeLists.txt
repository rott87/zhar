cmake_minimum_required(VERSION 3.15)
project(ZharCppCore VERSION 2.2.2 LANGUAGES CXX)

# C++ standard - C++20 (може да се промени на 23 ако компилаторът поддържа)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# UTF-8 encoding - принудително UTF-8 вход/изпълнение
if(MSVC)
    # MSVC: /utf-8 flag
    add_compile_options(/utf-8)
    message(STATUS "MSVC: UTF-8 encoding enabled (/utf-8)")
else()
    # GCC/Clang: -finput-charset=UTF-8 -fexec-charset=UTF-8
    add_compile_options(-finput-charset=UTF-8 -fexec-charset=UTF-8)
    message(STATUS "GCC/Clang: UTF-8 encoding enabled (-finput-charset=UTF-8 -fexec-charset=UTF-8)")
endif()

# Build options
option(ZHAR_ENABLE_OPENMP "Enable OpenMP parallelization" ON)
option(ZHAR_ENABLE_TESTS "Build GoogleTest tests" ON)
option(ZHAR_ENABLE_SANITIZERS "Enable AddressSanitizer/UndefinedBehaviorSanitizer/ThreadSanitizer" OFF)
option(ZHAR_ENABLE_FUZZING "Enable libFuzzer fuzzing targets" OFF)
option(ZHAR_ENABLE_BENCHMARKS "Enable Google Benchmark" OFF)
option(ZHAR_ENABLE_PROPERTY_TESTS "Enable property-based tests (RapidCheck)" OFF)
option(ZHAR_V3 "Build v3 compiler (experimental)" OFF)

# Unicode support options
option(ZHAR_USE_ICU "Use ICU4C for Unicode normalization (recommended)" ON)
option(ZHAR_USE_UTFCPP "Use utfcpp header-only library for UTF-8 (fallback)" OFF)
option(ZHAR_USE_FMT "Use {fmt} library for formatting (UTF-8 safe)" ON)
option(ZHAR_USE_PCRE2 "Use PCRE2 for Unicode regex (recommended)" ON)
option(ZHAR_USE_ICU_REGEX "Use ICU regex instead of PCRE2" OFF)

# Default build type
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()

# Compiler flags - default optimizations
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -Wall -Wextra -Wpedantic")
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fPIC -fvisibility=hidden")

# C++20 features
target_compile_features(zhar_cpp_core PUBLIC cxx_std_20)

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

# Unicode support: ICU4C (нормализация/колации)
if(ZHAR_USE_ICU)
    find_package(ICU QUIET COMPONENTS uc i18n)
    if(ICU_FOUND)
        message(STATUS "ICU4C found: ${ICU_VERSION}")
        add_definitions(-DZHAR_USE_ICU=1)
    else()
        message(WARNING "ICU4C not found - falling back to utfcpp")
        message(WARNING "  Install: sudo apt-get install libicu-dev (Ubuntu) or sudo dnf install libicu-devel (Fedora)")
        set(ZHAR_USE_ICU OFF)
        set(ZHAR_USE_UTFCPP ON)
    endif()
endif()

# Unicode support: utfcpp (header-only fallback)
if(ZHAR_USE_UTFCPP AND NOT ZHAR_USE_ICU)
    include(FetchContent)
    FetchContent_Declare(
        utfcpp
        GIT_REPOSITORY https://github.com/nemtrif/utfcpp.git
        GIT_TAG v4.0.4
    )
    FetchContent_MakeAvailable(utfcpp)
    add_definitions(-DZHAR_USE_UTFCPP=1)
    message(STATUS "utfcpp: UTF-8 library (header-only)")
endif()

# Formatting: {fmt} library (UTF-8 safe)
if(ZHAR_USE_FMT)
    include(FetchContent)
    FetchContent_Declare(
        fmt
        GIT_REPOSITORY https://github.com/fmtlib/fmt.git
        GIT_TAG 10.2.1
    )
    FetchContent_MakeAvailable(fmt)
    add_definitions(-DZHAR_USE_FMT=1)
    message(STATUS "{fmt}: Formatting library (UTF-8 safe)")
endif()

# Regex: PCRE2 (Unicode regex with UCP/UTF flags)
if(ZHAR_USE_PCRE2 AND NOT ZHAR_USE_ICU_REGEX)
    find_package(PCRE2 QUIET)
    if(PCRE2_FOUND)
        message(STATUS "PCRE2 found: ${PCRE2_VERSION}")
        add_definitions(-DZHAR_USE_PCRE2=1)
    else()
        message(WARNING "PCRE2 not found - try installing libpcre2-dev (Ubuntu) or pcre2-devel (Fedora)")
        message(WARNING "Falling back to ICU regex")
        set(ZHAR_USE_PCRE2 OFF)
        set(ZHAR_USE_ICU_REGEX ON)
    endif()
endif()

# Regex: ICU regex (алтернатива на PCRE2)
if(ZHAR_USE_ICU_REGEX OR (ZHAR_USE_ICU AND NOT ZHAR_USE_PCRE2))
    if(ZHAR_USE_ICU AND ICU_FOUND)
        add_definitions(-DZHAR_USE_ICU_REGEX=1)
        message(STATUS "ICU regex: Using ICU for Unicode regex")
    else()
        message(WARNING "ICU regex requested but ICU not found")
        set(ZHAR_USE_ICU_REGEX OFF)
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
    unicode_utils.cpp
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

# C++20 features for target
target_compile_features(zhar_cpp_core PUBLIC cxx_std_20)

# UTF-8 encoding per target (в допълнение на глобалните опции)
if(MSVC)
    target_compile_options(zhar_cpp_core PRIVATE /utf-8)
else()
    target_compile_options(zhar_cpp_core PRIVATE -finput-charset=UTF-8 -fexec-charset=UTF-8)
endif()

# Link OpenMP if enabled
if(ZHAR_ENABLE_OPENMP AND OpenMP_CXX_FOUND)
    target_link_libraries(zhar_cpp_core PUBLIC OpenMP::OpenMP_CXX)
endif()

# Link Unicode libraries
if(ZHAR_USE_ICU AND ICU_FOUND)
    # ICU може да използва различни имена на цели в зависимост от версията
    if(TARGET ICU::uc AND TARGET ICU::i18n)
        target_link_libraries(zhar_cpp_core PUBLIC ICU::uc ICU::i18n)
    elseif(TARGET ICU::uc)
        target_link_libraries(zhar_cpp_core PUBLIC ICU::uc)
    elseif(ICU_LIBRARIES)
        target_link_libraries(zhar_cpp_core PUBLIC ${ICU_LIBRARIES})
        target_include_directories(zhar_cpp_core PUBLIC ${ICU_INCLUDE_DIRS})
    else()
        # Fallback: линквай директно библиотеките
        find_library(ICU_UC_LIB icuuc)
        find_library(ICU_I18N_LIB icui18n)
        if(ICU_UC_LIB AND ICU_I18N_LIB)
            target_link_libraries(zhar_cpp_core PUBLIC ${ICU_UC_LIB} ${ICU_I18N_LIB})
            target_include_directories(zhar_cpp_core PUBLIC ${ICU_INCLUDE_DIRS})
        endif()
    endif()
endif()

if(ZHAR_USE_UTFCPP)
    if(utfcpp_POPULATED)
        target_include_directories(zhar_cpp_core PUBLIC ${utfcpp_SOURCE_DIR}/source)
    else()
        # Fallback: ако utfcpp не е зареден, използвай локален header
        target_include_directories(zhar_cpp_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
    endif()
endif()

if(ZHAR_USE_FMT AND fmt_FOUND)
    target_link_libraries(zhar_cpp_core PUBLIC fmt::fmt)
endif()

if(ZHAR_USE_PCRE2 AND PCRE2_FOUND)
    target_link_libraries(zhar_cpp_core PUBLIC ${PCRE2_LIBRARIES})
    target_include_directories(zhar_cpp_core PUBLIC ${PCRE2_INCLUDE_DIRS})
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

install(FILES 
    zhar_cpp_core.h
    unicode_utils.h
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
            unicode_utils.cpp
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
    
    # C++20 features for v3 target
    target_compile_features(zhar_core_v3 PUBLIC cxx_std_20)
    
    # UTF-8 encoding for v3 target
    if(MSVC)
        target_compile_options(zhar_core_v3 PRIVATE /utf-8)
    else()
        target_compile_options(zhar_core_v3 PRIVATE -finput-charset=UTF-8 -fexec-charset=UTF-8)
    endif()
    
    if(ZHAR_ENABLE_OPENMP AND OpenMP_CXX_FOUND)
        target_link_libraries(zhar_core_v3 PUBLIC OpenMP::OpenMP_CXX)
    endif()
    
    # Link Unicode libraries for v3
    if(ZHAR_USE_ICU AND ICU_FOUND)
        if(TARGET ICU::uc AND TARGET ICU::i18n)
            target_link_libraries(zhar_core_v3 PUBLIC ICU::uc ICU::i18n)
        elseif(TARGET ICU::uc)
            target_link_libraries(zhar_core_v3 PUBLIC ICU::uc)
        elseif(ICU_LIBRARIES)
            target_link_libraries(zhar_core_v3 PUBLIC ${ICU_LIBRARIES})
            target_include_directories(zhar_core_v3 PUBLIC ${ICU_INCLUDE_DIRS})
        else()
            find_library(ICU_UC_LIB icuuc)
            find_library(ICU_I18N_LIB icui18n)
            if(ICU_UC_LIB AND ICU_I18N_LIB)
                target_link_libraries(zhar_core_v3 PUBLIC ${ICU_UC_LIB} ${ICU_I18N_LIB})
                target_include_directories(zhar_core_v3 PUBLIC ${ICU_INCLUDE_DIRS})
            endif()
        endif()
    endif()
    
    if(ZHAR_USE_UTFCPP)
        if(utfcpp_POPULATED)
            target_include_directories(zhar_core_v3 PUBLIC ${utfcpp_SOURCE_DIR}/source)
        else()
            target_include_directories(zhar_core_v3 PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
        endif()
    endif()
    
    if(ZHAR_USE_FMT AND fmt_FOUND)
        target_link_libraries(zhar_core_v3 PUBLIC fmt::fmt)
    endif()
    
    if(ZHAR_USE_PCRE2 AND PCRE2_FOUND)
        target_link_libraries(zhar_core_v3 PUBLIC ${PCRE2_LIBRARIES})
        target_include_directories(zhar_core_v3 PUBLIC ${PCRE2_INCLUDE_DIRS})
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
message(STATUS "UTF-8 encoding: Enabled (forced)")
message(STATUS "OpenMP: ${ZHAR_ENABLE_OPENMP}")
message(STATUS "Tests: ${ZHAR_ENABLE_TESTS}")
message(STATUS "Sanitizers: ${ZHAR_ENABLE_SANITIZERS}")
message(STATUS "Fuzzing: ${ZHAR_ENABLE_FUZZING}")
message(STATUS "Benchmarks: ${ZHAR_ENABLE_BENCHMARKS}")
message(STATUS "Property tests: ${ZHAR_ENABLE_PROPERTY_TESTS}")
message(STATUS "V3 Compiler: ${ZHAR_V3}")
message(STATUS "--- Unicode Support ---")
message(STATUS "ICU4C: ${ZHAR_USE_ICU}")
if(ZHAR_USE_ICU AND ICU_FOUND)
    message(STATUS "  ICU version: ${ICU_VERSION}")
endif()
message(STATUS "utfcpp: ${ZHAR_USE_UTFCPP}")
message(STATUS "{fmt}: ${ZHAR_USE_FMT}")
message(STATUS "PCRE2: ${ZHAR_USE_PCRE2}")
if(ZHAR_USE_PCRE2 AND PCRE2_FOUND)
    message(STATUS "  PCRE2 version: ${PCRE2_VERSION}")
endif()
message(STATUS "ICU regex: ${ZHAR_USE_ICU_REGEX}")
message(STATUS "======================================")
message(STATUS "")
