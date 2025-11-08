// -*- coding: utf-8 -*-
// core/native/cpp/kernels.cpp
// ЖАР C++ Kernels - Основна имплементация
#include "zhar_kernels.h"
#include <cmath>
#include <cstring>
#include <algorithm>
#include <stdexcept>
#include <chrono>
#include <unordered_map>
#include <string>

#ifdef _OPENMP
#include <omp.h>
#endif

namespace {
    // Глобални настройки
    int g_num_threads = 0; // 0 означава auto
    
    // ЖАР VM integration state
    bool g_vm_integration_enabled = false;
    size_t g_vm_heap_size = 0;
    
    // Performance tracking
    std::chrono::high_resolution_clock::time_point g_perf_start;
    std::unordered_map<std::string, std::pair<double, int>> g_perf_stats;
    
    // Helper функция за валидация на параметри
    inline bool is_valid_pointer(const void* ptr) {
        return ptr != nullptr;
    }
    
    // Helper функция за валидация на размери
    inline bool is_valid_size(int size) {
        return size > 0;
    }
    
    // ЖАР-specific type detection
    inline bool is_zhar_number_float(const void* number_ptr) {
        // Simplified type detection - в реалността ще се интегрира с ЖАР type system
        const float* f_ptr = static_cast<const float*>(number_ptr);
        return (*f_ptr != static_cast<int>(*f_ptr));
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

// ================================
// ЖАР-specific Integration Functions
// ================================

ZharStatus ZharProcessNumberArray(const void* numbers, int count, void* output) {
    if (!is_valid_pointer(numbers) || !is_valid_pointer(output) || !is_valid_size(count)) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    
    const float* input = static_cast<const float*>(numbers);
    float* result = static_cast<float*>(output);
    
    #pragma omp parallel for
    for (int i = 0; i < count; ++i) {
        // ЖАР number processing - optimized for ЖАР VM типове
        if (is_zhar_number_float(&input[i])) {
            result[i] = input[i] * 1.0f; // Float preservation
        } else {
            result[i] = static_cast<float>(static_cast<int>(input[i])); // Integer conversion
        }
    }
    
    return ZHAR_SUCCESS;
}

ZharStatus ZharStringOperations(const char* str, int length, char* output) {
    if (!is_valid_pointer(str) || !is_valid_pointer(output) || !is_valid_size(length)) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    
    // ЖАР-specific string processing with Bulgarian character support
    for (int i = 0; i < length && str[i] != '\0'; ++i) {
        unsigned char c = static_cast<unsigned char>(str[i]);
        
        // UTF-8 Bulgarian character handling
        if (c >= 0xD0 && c <= 0xDF) {
            // Cyrillic characters - preserve encoding
            output[i] = str[i];
        } else if (c >= 'a' && c <= 'z') {
            // ASCII lowercase
            output[i] = c - 32; // Convert to uppercase
        } else if (c >= 'A' && c <= 'Z') {
            // ASCII uppercase
            output[i] = c + 32; // Convert to lowercase
        } else {
            // Preserve other characters
            output[i] = str[i];
        }
    }
    
    return ZHAR_SUCCESS;
}

ZharStatus ZharListAcceleration(const void** items, int count, void** output) {
    if (!is_valid_pointer(items) || !is_valid_pointer(output) || !is_valid_size(count)) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    
    // ЖАР list operations with VM optimization
    #pragma omp parallel for
    for (int i = 0; i < count; ++i) {
        if (is_valid_pointer(items[i])) {
            // Memory-aligned copy for ЖАР VM efficiency
            output[i] = const_cast<void*>(items[i]);
        } else {
            output[i] = nullptr;
        }
    }
    
    return ZHAR_SUCCESS;
}

ZharStatus ZharVMOpcodeAccel(const void* opcode_data, int opcode_size, void* result) {
    if (!is_valid_pointer(opcode_data) || !is_valid_pointer(result) || !is_valid_size(opcode_size)) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    
    const unsigned char* opcodes = static_cast<const unsigned char*>(opcode_data);
    int* output = static_cast<int*>(result);
    
    // ЖАР VM opcode acceleration
    *output = 0;
    for (int i = 0; i < opcode_size; ++i) {
        switch (opcodes[i]) {
            case 0x01: // ЖАР_ADD
                *output += 1;
                break;
            case 0x02: // ЖАР_SUB
                *output += 2;
                break;
            case 0x03: // ЖАР_MUL
                *output += 4;
                break;
            case 0x04: // ЖАР_DIV
                *output += 8;
                break;
            default:
                *output += 16; // Unknown opcode
                break;
        }
    }
    
    return ZHAR_SUCCESS;
}

// ================================
// Performance Profiling Functions
// ================================

void ZharPerfBegin() {
    g_perf_start = std::chrono::high_resolution_clock::now();
}

void ZharPerfEnd(const char* operation_name) {
    if (!is_valid_pointer(operation_name)) {
        return;
    }
    
    auto end_time = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration<double, std::milli>(end_time - g_perf_start).count();
    
    std::string op_name(operation_name);
    if (g_perf_stats.find(op_name) != g_perf_stats.end()) {
        g_perf_stats[op_name].first += duration;
        g_perf_stats[op_name].second += 1;
    } else {
        g_perf_stats[op_name] = std::make_pair(duration, 1);
    }
}

double ZharGetPerfStats(const char* operation_name) {
    if (!is_valid_pointer(operation_name)) {
        return -1.0;
    }
    
    std::string op_name(operation_name);
    auto it = g_perf_stats.find(op_name);
    if (it != g_perf_stats.end()) {
        return it->second.first / it->second.second; // Average time
    }
    return -1.0;
}

// ================================
// VM Memory Integration Functions
// ================================

void ZharInitVMMemoryIntegration(size_t heap_size) {
    g_vm_integration_enabled = true;
    g_vm_heap_size = heap_size;
}

void ZharNotifyGCCycle() {
    if (g_vm_integration_enabled) {
        // Можем да оптимизираме следващите операции
        // базирайки се на GC цикъла
        #ifdef _OPENMP
        omp_set_dynamic(1); // Enable dynamic threading adjustment
        #endif
    }
}

} // extern "C"
