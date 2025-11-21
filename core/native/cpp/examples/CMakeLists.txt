# Examples for ЖАР C++ Core

# Parallel execution example
add_executable(parallel_example
    parallel_example.cpp
)

target_link_libraries(parallel_example
    PRIVATE
    zhar_cpp_core
)

# Embedding example
add_executable(embedding_example
    embedding_example.cpp
)

target_link_libraries(embedding_example
    PRIVATE
    zhar_cpp_core
)

# Performance example
add_executable(performance_example
    performance_example.cpp
)

target_link_libraries(performance_example
    PRIVATE
    zhar_cpp_core
)

# Install examples
install(TARGETS parallel_example embedding_example performance_example
    RUNTIME DESTINATION bin/examples
)

