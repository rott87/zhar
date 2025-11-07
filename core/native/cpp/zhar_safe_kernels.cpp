// -*- coding: utf-8 -*-
// core/native/cpp/zhar_safe_kernels.cpp
// ЖАР Safe Kernels - RAII-based безопасни математически операции
#include "zhar_kernels.h"
#include "zhar_memory.hpp"
#include <memory>
#include <stdexcept>

namespace {
    using namespace zhar;
    
    // Type aliases
    using FloatMatrix = Matrix<float>;
    using FloatBuffer = AlignedBuffer<float>;
}

extern "C" {

// ================================
// Safe Matrix Operations с RAII
// ================================

/**
 * Safe матрично умножение с автоматично memory management
 * Създава временни buffer-и ако input/output се припокриват
 */
ZharStatus ZharSafeMatmulF32(const float* A, const float* B, float* C,
                             int M, int K, int N) {
    try {
        // Валидация
        if (!A || !B || !C) {
            return ZHAR_ERROR_NULL_POINTER;
        }
        if (M <= 0 || K <= 0 || N <= 0) {
            return ZHAR_ERROR_INVALID_PARAMS;
        }
        
        // Проверка за overlap - дали C се припокрива с A или B
        bool overlap_A = (C >= A && C < A + M * K) || (A >= C && A < C + M * N);
        bool overlap_B = (C >= B && C < B + K * N) || (B >= C && B < C + M * N);
        
        if (overlap_A || overlap_B) {
            // Създаваме временен buffer за безопасност
            auto temp_buffer = std::make_unique<FloatBuffer>(M * N);
            
            // Изчисляваме в временния buffer
            ZharStatus status = ZharMatmulF32(A, B, temp_buffer->data(), M, K, N);
            if (status != ZHAR_SUCCESS) {
                return status;
            }
            
            // Копираме резултата
            std::memcpy(C, temp_buffer->data(), M * N * sizeof(float));
        } else {
            // Директно изчисляване - няма overlap
            return ZharMatmulF32(A, B, C, M, K, N);
        }
        
        return ZHAR_SUCCESS;
        
    } catch (const std::bad_alloc&) {
        return ZHAR_ERROR_MEMORY_ALLOCATION;
    } catch (...) {
        return ZHAR_ERROR_INVALID_PARAMS;
    }
}

/**
 * Safe batch matrix multiplication с pool-based memory management
 */
ZharStatus ZharSafeBatchMatmulF32(const float* A, const float* B, float* C,
                                  int batch_size, int M, int K, int N) {
    try {
        // Валидация
        if (!A || !B || !C) {
            return ZHAR_ERROR_NULL_POINTER;
        }
        if (batch_size <= 0 || M <= 0 || K <= 0 || N <= 0) {
            return ZHAR_ERROR_INVALID_PARAMS;
        }
        
        const size_t matrix_a_size = M * K;
        const size_t matrix_b_size = K * N;
        const size_t matrix_c_size = M * N;
        
        // Използваме thread-local memory pools за temporary storage ако е нужно
        std::unique_ptr<FloatBuffer> temp_buffer_a, temp_buffer_b, temp_buffer_c;
        
        for (int b = 0; b < batch_size; b++) {
            const float* A_batch = A + b * matrix_a_size;
            const float* B_batch = B + b * matrix_b_size;
            float* C_batch = C + b * matrix_c_size;
            
            // Safe matmul за всяка матрица в batch-а
            ZharStatus status = ZharSafeMatmulF32(A_batch, B_batch, C_batch, M, K, N);
            if (status != ZHAR_SUCCESS) {
                return status;
            }
        }
        
        return ZHAR_SUCCESS;
        
    } catch (const std::bad_alloc&) {
        return ZHAR_ERROR_MEMORY_ALLOCATION;
    } catch (...) {
        return ZHAR_ERROR_INVALID_PARAMS;
    }
}

/**
 * Safe convolution 2D operation
 */
ZharStatus ZharConv2DF32(const float* input, const float* kernel, float* output,
                         int input_h, int input_w, int input_c,
                         int kernel_h, int kernel_w, int output_c,
                         int stride_h, int stride_w,
                         int pad_h, int pad_w) {
    try {
        // Валидация на параметри
        if (!input || !kernel || !output) {
            return ZHAR_ERROR_NULL_POINTER;
        }
        if (input_h <= 0 || input_w <= 0 || input_c <= 0 ||
            kernel_h <= 0 || kernel_w <= 0 || output_c <= 0 ||
            stride_h <= 0 || stride_w <= 0) {
            return ZHAR_ERROR_INVALID_PARAMS;
        }
        
        // Изчисли output размери
        const int output_h = (input_h + 2 * pad_h - kernel_h) / stride_h + 1;
        const int output_w = (input_w + 2 * pad_w - kernel_w) / stride_w + 1;
        
        if (output_h <= 0 || output_w <= 0) {
            return ZHAR_ERROR_INCOMPATIBLE_SHAPES;
        }
        
        // Convolution implementation
        #pragma omp parallel for collapse(3) if(output_c * output_h * output_w > 8192)
        for (int oc = 0; oc < output_c; oc++) {
            for (int oh = 0; oh < output_h; oh++) {
                for (int ow = 0; ow < output_w; ow++) {
                    float sum = 0.0f;
                    
                    // Convolution window
                    for (int kh = 0; kh < kernel_h; kh++) {
                        for (int kw = 0; kw < kernel_w; kw++) {
                            for (int ic = 0; ic < input_c; ic++) {
                                // Input coordinates с padding
                                const int ih = oh * stride_h + kh - pad_h;
                                const int iw = ow * stride_w + kw - pad_w;
                                
                                // Check bounds
                                if (ih >= 0 && ih < input_h && iw >= 0 && iw < input_w) {
                                    const int input_idx = ic * input_h * input_w + ih * input_w + iw;
                                    const int kernel_idx = oc * input_c * kernel_h * kernel_w +
                                                         ic * kernel_h * kernel_w +
                                                         kh * kernel_w + kw;
                                    sum += input[input_idx] * kernel[kernel_idx];
                                }
                            }
                        }
                    }
                    
                    const int output_idx = oc * output_h * output_w + oh * output_w + ow;
                    output[output_idx] = sum;
                }
            }
        }
        
        return ZHAR_SUCCESS;
        
    } catch (...) {
        return ZHAR_ERROR_INVALID_PARAMS;
    }
}

// ================================ 
// Memory Management Utilities
// ================================

/**
 * Създава aligned buffer с RAII управление
 */
void* ZharCreateAlignedBuffer(size_t size, size_t alignment) {
    try {
        auto buffer = std::make_unique<FloatBuffer>(size / sizeof(float), alignment);
        return buffer.release(); // Release ownership към caller
    } catch (...) {
        return nullptr;
    }
}

/**
 * Освобождава aligned buffer
 */
void ZharFreeAlignedBuffer(void* ptr) {
    if (ptr) {
        auto buffer = std::unique_ptr<FloatBuffer>(static_cast<FloatBuffer*>(ptr));
        // Автоматично се освобождава при destruction
    }
}

/**
 * Memory pool статистики
 */
ZharStatus ZharGetMemoryStats(int* small_available, int* medium_available, int* large_available) {
    try {
        if (small_available) {
            *small_available = static_cast<int>(ThreadLocalPools::small().available_count());
        }
        if (medium_available) {
            *medium_available = static_cast<int>(ThreadLocalPools::medium().available_count());
        }
        if (large_available) {
            *large_available = static_cast<int>(ThreadLocalPools::large().available_count());
        }
        return ZHAR_SUCCESS;
    } catch (...) {
        return ZHAR_ERROR_INVALID_PARAMS;
    }
}

} // extern "C"