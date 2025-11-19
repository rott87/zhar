/**
 * ЖАР C++ Core v2 - Implementation
 * 
 * High-performance vector operations with optional OpenMP parallelization
 */

#include "zhar_cpp_core.h"
#include <cstring>
#include <numeric>
#include <algorithm>

#ifdef _OPENMP
#include <omp.h>
#endif

// Version string
extern "C" const char* zhar_version(void) {
    return "2.2.24";
}

// Vector sum i64
extern "C" int64_t zhar_vector_sum_i64(const int64_t* data, size_t len) {
    if (!data || len == 0) {
        return 0;
    }
    
#ifdef _OPENMP
    if (len > 10000) {
        // Parallel reduction for large arrays
        int64_t sum = 0;
        #pragma omp parallel for reduction(+:sum)
        for (size_t i = 0; i < len; ++i) {
            sum += data[i];
        }
        return sum;
    }
#endif
    
    // Sequential for small arrays
    return std::accumulate(data, data + len, int64_t(0));
}

// Vector sum f64
double zhar_vector_sum_f64(const double* data, size_t len) {
    if (!data || len == 0) {
        return 0.0;
    }
    
#ifdef _OPENMP
    if (len > 10000) {
        // Parallel reduction for large arrays
        double sum = 0.0;
        #pragma omp parallel for reduction(+:sum)
        for (size_t i = 0; i < len; ++i) {
            sum += data[i];
        }
        return sum;
    }
#endif
    
    // Sequential for small arrays
    return std::accumulate(data, data + len, 0.0);
}

// Vector dot product i64
extern "C" int64_t zhar_vector_dot_i64(const int64_t* a, const int64_t* b, size_t len) {
    if (!a || !b || len == 0) {
        return 0;
    }
    
#ifdef _OPENMP
    if (len > 10000) {
        // Parallel reduction for large arrays
        int64_t dot = 0;
        #pragma omp parallel for reduction(+:dot)
        for (size_t i = 0; i < len; ++i) {
            dot += a[i] * b[i];
        }
        return dot;
    }
#endif
    
    // Sequential for small arrays
    int64_t dot = 0;
    for (size_t i = 0; i < len; ++i) {
        dot += a[i] * b[i];
    }
    return dot;
}

// Vector dot product f64
double zhar_vector_dot_f64(const double* a, const double* b, size_t len) {
    if (!a || !b || len == 0) {
        return 0.0;
    }
    
#ifdef _OPENMP
    if (len > 10000) {
        // Parallel reduction for large arrays
        double dot = 0.0;
        #pragma omp parallel for reduction(+:dot)
        for (size_t i = 0; i < len; ++i) {
            dot += a[i] * b[i];
        }
        return dot;
    }
#endif
    
    // Sequential for small arrays
    double dot = 0.0;
    for (size_t i = 0; i < len; ++i) {
        dot += a[i] * b[i];
    }
    return dot;
}

// Vector add i64 (in-place)
extern "C" int zhar_vector_add_i64(int64_t* a, const int64_t* b, size_t len) {
    if (!a || !b || len == 0) {
        return -1;
    }
    
#ifdef _OPENMP
    if (len > 10000) {
        #pragma omp parallel for
        for (size_t i = 0; i < len; ++i) {
            a[i] += b[i];
        }
        return 0;
    }
#endif
    
    // Sequential for small arrays
    for (size_t i = 0; i < len; ++i) {
        a[i] += b[i];
    }
    return 0;
}

// Vector add f64 (in-place)
extern "C" int zhar_vector_add_f64(double* a, const double* b, size_t len) {
    if (!a || !b || len == 0) {
        return -1;
    }
    
#ifdef _OPENMP
    if (len > 10000) {
        #pragma omp parallel for
        for (size_t i = 0; i < len; ++i) {
            a[i] += b[i];
        }
        return 0;
    }
#endif
    
    // Sequential for small arrays
    for (size_t i = 0; i < len; ++i) {
        a[i] += b[i];
    }
    return 0;
}

// Vector add i64 (out-of-place)
extern "C" int zhar_vector_add_i64_out(const int64_t* a, const int64_t* b, int64_t* out, size_t len) {
    if (!a || !b || !out || len == 0) {
        return -1;
    }
    
#ifdef _OPENMP
    if (len > 10000) {
        #pragma omp parallel for
        for (size_t i = 0; i < len; ++i) {
            out[i] = a[i] + b[i];
        }
        return 0;
    }
#endif
    
    // Sequential for small arrays
    for (size_t i = 0; i < len; ++i) {
        out[i] = a[i] + b[i];
    }
    return 0;
}

// Vector add f64 (out-of-place)
extern "C" int zhar_vector_add_f64_out(const double* a, const double* b, double* out, size_t len) {
    if (!a || !b || !out || len == 0) {
        return -1;
    }
    
#ifdef _OPENMP
    if (len > 10000) {
        #pragma omp parallel for
        for (size_t i = 0; i < len; ++i) {
            out[i] = a[i] + b[i];
        }
        return 0;
    }
#endif
    
    // Sequential for small arrays
    for (size_t i = 0; i < len; ++i) {
        out[i] = a[i] + b[i];
    }
    return 0;
}


