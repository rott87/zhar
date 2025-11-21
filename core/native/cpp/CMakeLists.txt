# cspell:words недеструктивен линкнати
cmake_minimum_required(VERSION 3.15)
project(ZharCppCore VERSION 2.2.24 LANGUAGES CXX)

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
option(ZHAR_ENABLE_EXAMPLES "Build example programs" ON)
option(ZHAR_ENABLE_BENCHMARKS "Enable performance benchmarks" OFF)
option(ZHAR_ENABLE_SANITIZERS "Enable AddressSanitizer/UndefinedBehaviorSanitizer/ThreadSanitizer" OFF)
option(ZHAR_ENABLE_FUZZING "Enable libFuzzer fuzzing targets" OFF)
option(ZHAR_ENABLE_PROPERTY_TESTS "Enable property-based tests (RapidCheck)" OFF)
option(ZHAR_V3 "Build v3 compiler (experimental)" OFF)
option(ZHAR_ENABLE_PROFILING "Enable performance profiling support" ON)

# Unicode support options
option(ZHAR_USE_ICU "Use ICU4C for Unicode normalization (recommended)" ON)
option(ZHAR_USE_UTFCPP "Use utfcpp header-only library for UTF-8 (fallback)" OFF)
option(ZHAR_USE_FMT "Use {fmt} library for formatting (UTF-8 safe)" ON)

# Regex backend option (PCRE2 or ICU)
# PCRE2 е препоръчителен, но ако не е наличен, автоматично се използва ICU
set(ZHAR_REGEX_BACKEND "PCRE2" CACHE STRING "Regex backend for Zhar (PCRE2 or ICU)")
set_property(CACHE ZHAR_REGEX_BACKEND PROPERTY STRINGS PCRE2 ICU)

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
# OpenMP се линква чрез импортираната цел OpenMP::OpenMP_CXX при target_link_libraries
# Не добавяме флагове ръчно - целта автоматично добавя необходимите флагове
if(ZHAR_ENABLE_OPENMP)
    find_package(OpenMP)
    if(OpenMP_CXX_FOUND)
        message(STATUS "OpenMP found: ${OpenMP_CXX_VERSION}")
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

# Regex backend: PCRE2 или ICU
# PCRE2 е препоръчителен поради по-добра производителност и по-активна поддръжка
# Ако PCRE2 не е наличен, автоматично се използва ICU (недеструктивен fallback)
# Забележка: Това е само за regex. ICU за нормализация се управлява отделно чрез ZHAR_USE_ICU

# Sanitizers
# Sanitizers се прилагат само за Debug/RelWithDebInfo конфигурации и само за GCC/Clang
# Използваме generator expressions за условно добавяне на флагове към целите
if(ZHAR_ENABLE_SANITIZERS)
    if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        message(STATUS "Sanitizers enabled: ASan, UBSan (will be applied to Debug/RelWithDebInfo builds)")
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
    semantics/typecheck/typechecker.cpp
    frontend/lexer/lexer.cpp
    frontend/ast/node.cpp
    frontend/parser/parser.cpp
    ir/zir/zir.cpp
    ir/zir/zir_generator.cpp
    backend/vm/vm.cpp
    backend/vm/vm_parallel.cpp
    backend/vm/vm_builtins.cpp
    backend/vm/vm_perf.cpp
    ffi/c_abi_vm.cpp
    ffi/cpp_wrapper.cpp
    memory/arena.cpp
    memory/safety_wrappers.cpp
    parallel/thread_pool.cpp
)

# Create shared library libzhar_cpp_core
add_library(zhar_cpp_core SHARED ${ZHAR_CORE_SOURCES})

# Include directories for frontend files
target_include_directories(zhar_cpp_core PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}
    ${CMAKE_CURRENT_SOURCE_DIR}/frontend
    ${CMAKE_CURRENT_SOURCE_DIR}/frontend/lexer
    ${CMAKE_CURRENT_SOURCE_DIR}/frontend/ast
    ${CMAKE_CURRENT_SOURCE_DIR}/frontend/parser
    ${CMAKE_CURRENT_SOURCE_DIR}/ir
    ${CMAKE_CURRENT_SOURCE_DIR}/ir/zir
    ${CMAKE_CURRENT_SOURCE_DIR}/backend
    ${CMAKE_CURRENT_SOURCE_DIR}/backend/vm
    ${CMAKE_CURRENT_SOURCE_DIR}/memory
    ${CMAKE_CURRENT_SOURCE_DIR}/parallel
)

# Set library properties
set_target_properties(zhar_cpp_core PROPERTIES
    OUTPUT_NAME "zhar_cpp_core"
    VERSION ${PROJECT_VERSION}
    SOVERSION 2
    CXX_VISIBILITY_PRESET default
    VISIBILITY_INLINES_HIDDEN OFF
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

# Sanitizers (AddressSanitizer, UndefinedBehaviorSanitizer)
# Прилагат се само за Debug/RelWithDebInfo конфигурации и само за GCC/Clang
# Използваме generator expressions за условно добавяне на флагове
if(ZHAR_ENABLE_SANITIZERS)
    if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        target_compile_options(zhar_cpp_core PRIVATE
            $<$<AND:$<NOT:$<CXX_COMPILER_ID:MSVC>>,$<OR:$<CONFIG:Debug>,$<CONFIG:RelWithDebInfo>>>:-fsanitize=address,undefined>
            $<$<AND:$<NOT:$<CXX_COMPILER_ID:MSVC>>,$<OR:$<CONFIG:Debug>,$<CONFIG:RelWithDebInfo>>>:-fno-omit-frame-pointer>
        )
        target_link_options(zhar_cpp_core PRIVATE
            $<$<AND:$<NOT:$<CXX_COMPILER_ID:MSVC>>,$<OR:$<CONFIG:Debug>,$<CONFIG:RelWithDebInfo>>>:-fsanitize=address,undefined>
        )
    endif()
endif()

# Link Unicode libraries
if(ZHAR_USE_ICU AND ICU_FOUND)
    # ICU библиотеки: icuuc (ICU::uc) и icui18n (ICU::i18n)
    # И двете библиотеки са задължителни за пълна Unicode поддръжка
    if(TARGET ICU::uc AND TARGET ICU::i18n)
        # Най-добрият случай: използваме CMake целите
        target_link_libraries(zhar_cpp_core PUBLIC ICU::uc ICU::i18n)
    elseif(ICU_LIBRARIES)
        # Използваме намерените ICU_LIBRARIES (обикновено съдържа и двете библиотеки)
        target_link_libraries(zhar_cpp_core PUBLIC ${ICU_LIBRARIES})
        target_include_directories(zhar_cpp_core PUBLIC ${ICU_INCLUDE_DIRS})
    else()
        # Fallback: линквай директно библиотеките icuuc и icui18n
        find_library(ICU_UC_LIB icuuc)
        find_library(ICU_I18N_LIB icui18n)
        if(ICU_UC_LIB AND ICU_I18N_LIB)
            target_link_libraries(zhar_cpp_core PUBLIC ${ICU_UC_LIB} ${ICU_I18N_LIB})
            target_include_directories(zhar_cpp_core PUBLIC ${ICU_INCLUDE_DIRS})
        else()
            message(WARNING "ICU libraries not found - icuuc and/or icui18n missing")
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

# Regex backend: PCRE2 или ICU
# Недеструктивен fallback: ако PCRE2 не е наличен, автоматично се използва ICU
if(ZHAR_REGEX_BACKEND STREQUAL "PCRE2")
    find_package(PCRE2 QUIET)
    if(PCRE2_FOUND)
        # Използваме правилната цел в зависимост от това коя е налична
        if(TARGET PCRE2::8BIT)
            target_link_libraries(zhar_cpp_core PUBLIC PCRE2::8BIT)
        elseif(TARGET PCRE2::pcre2-8)
            target_link_libraries(zhar_cpp_core PUBLIC PCRE2::pcre2-8)
        elseif(TARGET PCRE2::PCRE2)
            target_link_libraries(zhar_cpp_core PUBLIC PCRE2::PCRE2)
        elseif(PCRE2_LIBRARIES)
            target_link_libraries(zhar_cpp_core PUBLIC ${PCRE2_LIBRARIES})
            target_include_directories(zhar_cpp_core PUBLIC ${PCRE2_INCLUDE_DIRS})
        else()
            message(WARNING "PCRE2 found but no suitable target or libraries available")
            message(STATUS "PCRE2 not found → using ICU for regex.")
            set(ZHAR_REGEX_BACKEND "ICU" CACHE STRING "" FORCE)
        endif()
        if(ZHAR_REGEX_BACKEND STREQUAL "PCRE2")
            target_compile_definitions(zhar_cpp_core PUBLIC ZHAR_HAS_PCRE2=1)
            message(STATUS "Using PCRE2 for regex.")
        endif()
    else()
        message(STATUS "PCRE2 not found → using ICU for regex.")
        set(ZHAR_REGEX_BACKEND "ICU" CACHE STRING "" FORCE)
    endif()
endif()

if(ZHAR_REGEX_BACKEND STREQUAL "ICU")
    # ICU за regex изисква ICU библиотеките (които вече са линкнати за нормализация)
    if(ZHAR_USE_ICU AND ICU_FOUND)
        target_compile_definitions(zhar_cpp_core PUBLIC ZHAR_USE_ICU_REGEX=1)
        message(STATUS "Using ICU (UnicodeRegex) for regex.")
    else()
        # Ако ICU не е наличен, опитай да го намерим (без REQUIRED, за да не спре компилацията)
        find_package(ICU QUIET COMPONENTS uc i18n)
        if(ICU_FOUND)
            target_link_libraries(zhar_cpp_core PUBLIC ICU::uc ICU::i18n)
            target_compile_definitions(zhar_cpp_core PUBLIC ZHAR_USE_ICU_REGEX=1)
            message(STATUS "Using ICU (UnicodeRegex) for regex.")
        else()
            message(WARNING "ICU not found for regex backend. Falling back to PCRE2 or disabling regex support.")
            # Върни се към PCRE2, ако е наличен
            find_package(PCRE2 QUIET)
            if(PCRE2_FOUND)
                if(TARGET PCRE2::8BIT)
                    target_link_libraries(zhar_cpp_core PUBLIC PCRE2::8BIT)
                elseif(TARGET PCRE2::pcre2-8)
                    target_link_libraries(zhar_cpp_core PUBLIC PCRE2::pcre2-8)
                elseif(TARGET PCRE2::PCRE2)
                    target_link_libraries(zhar_cpp_core PUBLIC PCRE2::PCRE2)
                elseif(PCRE2_LIBRARIES)
                    target_link_libraries(zhar_cpp_core PUBLIC ${PCRE2_LIBRARIES})
                    target_include_directories(zhar_cpp_core PUBLIC ${PCRE2_INCLUDE_DIRS})
                endif()
                target_compile_definitions(zhar_cpp_core PUBLIC ZHAR_HAS_PCRE2=1)
                message(STATUS "Falling back to PCRE2 for regex.")
                set(ZHAR_REGEX_BACKEND "PCRE2" CACHE STRING "" FORCE)
            else()
                message(WARNING "Neither ICU nor PCRE2 available for regex. Regex support will be limited.")
            endif()
        endif()
    endif()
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

# Examples
if(ZHAR_ENABLE_EXAMPLES)
    add_subdirectory(examples)
endif()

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
        frontend/ast/node.cpp
        frontend/lexer/lexer.cpp
        frontend/parser/parser.cpp
        semantics/typecheck/typechecker.cpp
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

    # Sanitizers (AddressSanitizer, UndefinedBehaviorSanitizer) for v3
    # Прилагат се само за Debug/RelWithDebInfo конфигурации и само за GCC/Clang
    # Използваме generator expressions за условно добавяне на флагове
    if(ZHAR_ENABLE_SANITIZERS)
        if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
            target_compile_options(zhar_core_v3 PRIVATE
                $<$<AND:$<NOT:$<CXX_COMPILER_ID:MSVC>>,$<OR:$<CONFIG:Debug>,$<CONFIG:RelWithDebInfo>>>:-fsanitize=address,undefined>
                $<$<AND:$<NOT:$<CXX_COMPILER_ID:MSVC>>,$<OR:$<CONFIG:Debug>,$<CONFIG:RelWithDebInfo>>>:-fno-omit-frame-pointer>
            )
            target_link_options(zhar_core_v3 PRIVATE
                $<$<AND:$<NOT:$<CXX_COMPILER_ID:MSVC>>,$<OR:$<CONFIG:Debug>,$<CONFIG:RelWithDebInfo>>>:-fsanitize=address,undefined>
            )
        endif()
    endif()

    # Link Unicode libraries for v3
    if(ZHAR_USE_ICU AND ICU_FOUND)
        # ICU библиотеки: icuuc (ICU::uc) и icui18n (ICU::i18n)
        # И двете библиотеки са задължителни за пълна Unicode поддръжка
        if(TARGET ICU::uc AND TARGET ICU::i18n)
            # Най-добрият случай: използваме CMake целите
            target_link_libraries(zhar_core_v3 PUBLIC ICU::uc ICU::i18n)
        elseif(ICU_LIBRARIES)
            # Използваме намерените ICU_LIBRARIES (обикновено съдържа и двете библиотеки)
            target_link_libraries(zhar_core_v3 PUBLIC ${ICU_LIBRARIES})
            target_include_directories(zhar_core_v3 PUBLIC ${ICU_INCLUDE_DIRS})
        else()
            # Fallback: линквай директно библиотеките icuuc и icui18n
            find_library(ICU_UC_LIB icuuc)
            find_library(ICU_I18N_LIB icui18n)
            if(ICU_UC_LIB AND ICU_I18N_LIB)
                target_link_libraries(zhar_core_v3 PUBLIC ${ICU_UC_LIB} ${ICU_I18N_LIB})
                target_include_directories(zhar_core_v3 PUBLIC ${ICU_INCLUDE_DIRS})
            else()
                message(WARNING "ICU libraries not found - icuuc and/or icui18n missing")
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

    # Regex backend: PCRE2 или ICU for v3
    # Недеструктивен fallback: ако PCRE2 не е наличен, автоматично се използва ICU
    if(ZHAR_REGEX_BACKEND STREQUAL "PCRE2")
        find_package(PCRE2 QUIET)
        if(PCRE2_FOUND)
            # Използваме правилната цел в зависимост от това коя е налична
            if(TARGET PCRE2::8BIT)
                target_link_libraries(zhar_core_v3 PUBLIC PCRE2::8BIT)
            elseif(TARGET PCRE2::pcre2-8)
                target_link_libraries(zhar_core_v3 PUBLIC PCRE2::pcre2-8)
            elseif(TARGET PCRE2::PCRE2)
                target_link_libraries(zhar_core_v3 PUBLIC PCRE2::PCRE2)
            elseif(PCRE2_LIBRARIES)
                target_link_libraries(zhar_core_v3 PUBLIC ${PCRE2_LIBRARIES})
                target_include_directories(zhar_core_v3 PUBLIC ${PCRE2_INCLUDE_DIRS})
            else()
                message(WARNING "PCRE2 found but no suitable target or libraries available")
                message(STATUS "PCRE2 not found → using ICU for regex.")
                set(ZHAR_REGEX_BACKEND "ICU" CACHE STRING "" FORCE)
            endif()
            if(ZHAR_REGEX_BACKEND STREQUAL "PCRE2")
                target_compile_definitions(zhar_core_v3 PUBLIC ZHAR_HAS_PCRE2=1)
                message(STATUS "Using PCRE2 for regex (v3).")
            endif()
        else()
            message(STATUS "PCRE2 not found → using ICU for regex (v3).")
            set(ZHAR_REGEX_BACKEND "ICU" CACHE STRING "" FORCE)
        endif()
    endif()

    if(ZHAR_REGEX_BACKEND STREQUAL "ICU")
        # ICU за regex изисква ICU библиотеките (които вече са линкнати за нормализация)
        if(ZHAR_USE_ICU AND ICU_FOUND)
            target_compile_definitions(zhar_core_v3 PUBLIC ZHAR_USE_ICU_REGEX=1)
            message(STATUS "Using ICU (UnicodeRegex) for regex (v3).")
        else()
            # Ако ICU не е наличен, опитай да го намерим (без REQUIRED, за да не спре компилацията)
            find_package(ICU QUIET COMPONENTS uc i18n)
            if(ICU_FOUND)
                target_link_libraries(zhar_core_v3 PUBLIC ICU::uc ICU::i18n)
                target_compile_definitions(zhar_core_v3 PUBLIC ZHAR_USE_ICU_REGEX=1)
                message(STATUS "Using ICU (UnicodeRegex) for regex (v3).")
            else()
                message(WARNING "ICU not found for regex backend (v3). Falling back to PCRE2 or disabling regex support.")
                # Върни се към PCRE2, ако е наличен
                find_package(PCRE2 QUIET)
                if(PCRE2_FOUND)
                    if(TARGET PCRE2::8BIT)
                        target_link_libraries(zhar_core_v3 PUBLIC PCRE2::8BIT)
                    elseif(TARGET PCRE2::pcre2-8)
                        target_link_libraries(zhar_core_v3 PUBLIC PCRE2::pcre2-8)
                    elseif(TARGET PCRE2::PCRE2)
                        target_link_libraries(zhar_core_v3 PUBLIC PCRE2::PCRE2)
                    elseif(PCRE2_LIBRARIES)
                        target_link_libraries(zhar_core_v3 PUBLIC ${PCRE2_LIBRARIES})
                        target_include_directories(zhar_core_v3 PUBLIC ${PCRE2_INCLUDE_DIRS})
                    endif()
                    target_compile_definitions(zhar_core_v3 PUBLIC ZHAR_HAS_PCRE2=1)
                    message(STATUS "Falling back to PCRE2 for regex (v3).")
                    set(ZHAR_REGEX_BACKEND "PCRE2" CACHE STRING "" FORCE)
                else()
                    message(WARNING "Neither ICU nor PCRE2 available for regex (v3). Regex support will be limited.")
                endif()
            endif()
        endif()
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
        tests/unit/test_c_abi_vm.cpp
        tests/unit/test_memory_arena.cpp
        tests/unit/test_memory_ref_counted.cpp
        tests/unit/test_memory_safety_wrappers.cpp
        tests/unit/test_parallel_thread_pool.cpp
        tests/unit/test_parallel_channel.cpp
        tests/test_vectors.cpp
        tests/test_version.cpp
        tests/test_builtins.cpp
        tests/integration/test_builtin_integration.cpp
        tests/golden_tests.cpp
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
    
    # Golden tests executable (uses only frontend, no VM dependencies)
    add_executable(zhar_golden_tests
        tests/golden_tests.cpp
        frontend/lexer/lexer.cpp
        frontend/parser/parser.cpp
        frontend/ast/node.cpp
        diagnostics/error.cpp
        unicode_utils.cpp
    )
    
    target_include_directories(zhar_golden_tests
        PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}
        ${CMAKE_CURRENT_SOURCE_DIR}/..
        ${CMAKE_CURRENT_SOURCE_DIR}/frontend
        ${CMAKE_CURRENT_SOURCE_DIR}/frontend/lexer
        ${CMAKE_CURRENT_SOURCE_DIR}/frontend/parser
        ${CMAKE_CURRENT_SOURCE_DIR}/frontend/ast
        ${CMAKE_CURRENT_SOURCE_DIR}/diagnostics
    )
    
    target_link_libraries(zhar_golden_tests
        PRIVATE
        GTest::gtest
        GTest::gtest_main
    )
    
    # Link ICU libraries if available
    if(ZHAR_USE_ICU AND ICU_FOUND)
        if(TARGET ICU::uc AND TARGET ICU::i18n)
            target_link_libraries(zhar_golden_tests PRIVATE ICU::uc ICU::i18n)
        elseif(ICU_LIBRARIES)
            target_link_libraries(zhar_golden_tests PRIVATE ${ICU_LIBRARIES})
            target_include_directories(zhar_golden_tests PRIVATE ${ICU_INCLUDE_DIRS})
        endif()
    endif()
    
    # C++20 features
    target_compile_features(zhar_golden_tests PUBLIC cxx_std_20)
    
    add_test(NAME GoldenTests COMMAND zhar_golden_tests)
    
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
message(STATUS "Regex backend: ${ZHAR_REGEX_BACKEND}")
if(ZHAR_REGEX_BACKEND STREQUAL "PCRE2")
    find_package(PCRE2 QUIET)
    if(PCRE2_FOUND)
        message(STATUS "  PCRE2 version: ${PCRE2_VERSION}")
    endif()
elseif(ZHAR_REGEX_BACKEND STREQUAL "ICU")
    message(STATUS "  Using ICU (UnicodeRegex) for regex")
endif()
message(STATUS "======================================")
message(STATUS "")
