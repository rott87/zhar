// -*- coding: utf-8 -*-
// core/native/cpp/kernels.cpp
// ЖАР C++ Kernels - Основна имплементация
#include "zhar_kernels.h"
#include <cmath>
#include <cstring>
#include <algorithm>
#include <stdexcept>

#ifdef _OPENMP
#include <omp.h>
#endif

namespace {
    // Глобални настройки
    int g_num_threads = 0; // 0 означава auto
    
    // Helper функция за валидация на параметри
    inline bool is_valid_pointer(const void* ptr) {
        return ptr != nullptr;
    }
    
    // Helper функция за валидация на размери
    inline bool is_valid_size(int size) {
        return size > 0;
    }
}

extern "C" {

// ================================
// Версия и информация
// ================================

void ZharGetVersion(int* major, int* minor, int* patch) {
    if (major) *major = ZHAR_KERNELS_VERSION_MAJOR;
    if (minor) *minor = ZHAR_KERNELS_VERSION_MINOR; 
    if (patch) *patch = ZHAR_KERNELS_VERSION_PATCH;
}

void ZharGetThreadingInfo(int* max_threads, int* is_openmp_enabled) {
    if (max_threads) {
#ifdef _OPENMP
        *max_threads = omp_get_max_threads();
#else
        *max_threads = 1;
#endif
    }
    
    if (is_openmp_enabled) {
#ifdef _OPENMP
        *is_openmp_enabled = 1;
#else
        *is_openmp_enabled = 0;
#endif
    }
}

ZharStatus ZharSetNumThreads(int num_threads) {
    if (num_threads < 0) {
        return ZHAR_ERROR_INVALID_PARAMS;
    }
    
    g_num_threads = num_threads;
    
#ifdef _OPENMP
    if (num_threads == 0) {
        // Auto mode - използваме системните настройки
        omp_set_num_threads(omp_get_max_threads());
    } else {
        omp_set_num_threads(num_threads);
    }
#endif
    
    return ZHAR_SUCCESS;
}

const char* ZharGetStatusString(ZharStatus status) {
    switch (status) {
        case ZHAR_SUCCESS: return "Success";
        case ZHAR_ERROR_INVALID_PARAMS: return "Invalid parameters";
        case ZHAR_ERROR_NULL_POINTER: return "Null pointer";
        case ZHAR_ERROR_INCOMPATIBLE_SHAPES: return "Incompatible shapes";
        case ZHAR_ERROR_MEMORY_ALLOCATION: return "Memory allocation failed";
        case ZHAR_ERROR_NOT_IMPLEMENTED: return "Not implemented";
        default: return "Unknown error";
    }
}

// ================================
// Основни математически операции
// ================================

// In-place ReLU върху float32 буфер
ZharStatus ZharReluInplaceF32(float* x, int n) {
    if (!is_valid_pointer(x)) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    if (!is_valid_size(n)) {
        return ZHAR_ERROR_INVALID_PARAMS;
    }
    
    #pragma omp parallel for if(n > 32768)
    for (int i = 0; i < n; i++) {
        if (x[i] < 0.0f) {
            x[i] = 0.0f;
        }
    }
    
    return ZHAR_SUCCESS;
}

// Матрично умножение C = A(MxK) @ B(KxN), всички са row-major, float32
ZharStatus ZharMatmulF32(const float* A, const float* B, float* C,
                         int M, int K, int N) {
    // Валидация на параметри
    if (!is_valid_pointer(A) || !is_valid_pointer(B) || !is_valid_pointer(C)) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    if (!is_valid_size(M) || !is_valid_size(K) || !is_valid_size(N)) {
        return ZHAR_ERROR_INVALID_PARAMS;
    }
    
    #pragma omp parallel for collapse(2) if(M * N > 4096)
    for (int i = 0; i < M; i++) {
        for (int j = 0; j < N; j++) {
            float sum = 0.0f;
            const int arow = i * K;
            
            for (int t = 0; t < K; t++) {
                sum += A[arow + t] * B[t * N + j];
            }
            
            C[i * N + j] = sum;
        }
    }
    
    return ZHAR_SUCCESS;
}

// ================================
// Разширени математически функции
// ================================

ZharStatus ZharSoftmaxF32(const float* x, float* output, 
                          int batch_size, int features) {
    if (!is_valid_pointer(x) || !is_valid_pointer(output)) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    if (!is_valid_size(batch_size) || !is_valid_size(features)) {
        return ZHAR_ERROR_INVALID_PARAMS;
    }
    
    #pragma omp parallel for if(batch_size > 32)
    for (int b = 0; b < batch_size; b++) {
        const float* x_batch = x + b * features;
        float* out_batch = output + b * features;
        
        // Намери максимума за numeric stability
        float max_val = x_batch[0];
        for (int i = 1; i < features; i++) {
            max_val = std::max(max_val, x_batch[i]);
        }
        
        // Изчисли exp(x - max) и сумата
        float sum = 0.0f;
        for (int i = 0; i < features; i++) {
            out_batch[i] = std::exp(x_batch[i] - max_val);
            sum += out_batch[i];
        }
        
        // Нормализация
        const float inv_sum = 1.0f / sum;
        for (int i = 0; i < features; i++) {
            out_batch[i] *= inv_sum;
        }
    }
    
    return ZHAR_SUCCESS;
}

ZharStatus ZharLayerNormF32(const float* x, const float* gamma, const float* beta,
                            float* output, int batch_size, int features, float eps) {
    if (!is_valid_pointer(x) || !is_valid_pointer(output)) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    if (!is_valid_size(batch_size) || !is_valid_size(features)) {
        return ZHAR_ERROR_INVALID_PARAMS;
    }
    if (eps <= 0.0f) {
        return ZHAR_ERROR_INVALID_PARAMS;
    }
    
    #pragma omp parallel for if(batch_size > 32)
    for (int b = 0; b < batch_size; b++) {
        const float* x_batch = x + b * features;
        float* out_batch = output + b * features;
        
        // Изчисли mean
        float mean = 0.0f;
        for (int i = 0; i < features; i++) {
            mean += x_batch[i];
        }
        mean /= features;
        
        // Изчисли variance
        float variance = 0.0f;
        for (int i = 0; i < features; i++) {
            float diff = x_batch[i] - mean;
            variance += diff * diff;
        }
        variance /= features;
        
        // Нормализация
        const float std_inv = 1.0f / std::sqrt(variance + eps);
        for (int i = 0; i < features; i++) {
            float normalized = (x_batch[i] - mean) * std_inv;
            
            // Приложи scale и bias ако са налични
            if (gamma && beta) {
                out_batch[i] = normalized * gamma[i] + beta[i];
            } else if (gamma) {
                out_batch[i] = normalized * gamma[i];
            } else if (beta) {
                out_batch[i] = normalized + beta[i];
            } else {
                out_batch[i] = normalized;
            }
        }
    }
    
    return ZHAR_SUCCESS;
}

ZharStatus ZharBatchMatmulF32(const float* A, const float* B, float* C,
                              int batch_size, int M, int K, int N) {
    if (!is_valid_pointer(A) || !is_valid_pointer(B) || !is_valid_pointer(C)) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    if (!is_valid_size(batch_size) || !is_valid_size(M) || 
        !is_valid_size(K) || !is_valid_size(N)) {
        return ZHAR_ERROR_INVALID_PARAMS;
    }
    
    const int matrix_size_a = M * K;
    const int matrix_size_b = K * N;
    const int matrix_size_c = M * N;
    
    #pragma omp parallel for if(batch_size > 4)
    for (int b = 0; b < batch_size; b++) {
        const float* A_batch = A + b * matrix_size_a;
        const float* B_batch = B + b * matrix_size_b;
        float* C_batch = C + b * matrix_size_c;
        
        // Използваме съществуващата matmul функция
        ZharMatmulF32(A_batch, B_batch, C_batch, M, K, N);
    }
    
    return ZHAR_SUCCESS;
}

} // extern "C"
