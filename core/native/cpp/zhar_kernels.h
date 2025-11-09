// -*- coding: utf-8 -*-
// core/native/cpp/zhar_kernels.h
// ЖАР C++ Kernels - Header файл
#ifndef ZHAR_KERNELS_H
#define ZHAR_KERNELS_H

#include <cstdint>
#include <cstddef>

// Версия на ЖАР C++ Kernels API
#define ZHAR_KERNELS_VERSION_MAJOR 2
#define ZHAR_KERNELS_VERSION_MINOR 1
#define ZHAR_KERNELS_VERSION_PATCH 0

// ЖАР-specific версия synchronization
#define ZHAR_INTEGRATION_VERSION "2.1.0"

// Return codes за error handling
typedef enum {
    ZHAR_SUCCESS = 0,
    ZHAR_ERROR_INVALID_PARAMS = -1,
    ZHAR_ERROR_NULL_POINTER = -2,
    ZHAR_ERROR_INCOMPATIBLE_SHAPES = -3,
    ZHAR_ERROR_MEMORY_ALLOCATION = -4,
    ZHAR_ERROR_NOT_IMPLEMENTED = -5,
    ZHAR_ERROR_RUNTIME_ERROR = -6
} ZharStatus;

// Data types
typedef enum {
    ZHAR_FLOAT32 = 0,
    ZHAR_FLOAT64 = 1,
    ZHAR_INT32 = 2,
    ZHAR_INT64 = 3
} ZharDataType;

#ifdef __cplusplus
extern "C" {
#endif

// ================================
// Основни математически операции
// ================================

/**
 * In-place ReLU активация върху float32 буфер
 * @param x Input/output буфер
 * @param n Брой елементи
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharReluInplaceF32(float* x, int n);

/**
 * Матрично умножение C = A @ B (всички float32, row-major)
 * @param A Матрица A (M x K)
 * @param B Матрица B (K x N) 
 * @param C Output матрица C (M x N)
 * @param M Брой редове в A
 * @param K Брой колони в A / редове в B
 * @param N Брой колони в B
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharMatmulF32(const float* A, const float* B, float* C,
                         int M, int K, int N);

// ================================
// Разширени математически функции
// ================================

/**
 * Softmax активация по последната ос
 * @param x Input буфер
 * @param output Output буфер (може да е същия като input)
 * @param batch_size Брой samples
 * @param features Брой features per sample
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharSoftmaxF32(const float* x, float* output, 
                          int batch_size, int features);

/**
 * Layer Normalization
 * @param x Input буфер
 * @param gamma Scale параметри (може да е NULL)
 * @param beta Bias параметри (може да е NULL)
 * @param output Output буфер  
 * @param batch_size Брой samples
 * @param features Брой features per sample
 * @param eps Epsilon стойност за numeric stability
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharLayerNormF32(const float* x, const float* gamma, const float* beta,
                            float* output, int batch_size, int features, float eps);

/**
 * Batch матрично умножение
 * @param A Batch of matrices A (batch_size x M x K)
 * @param B Batch of matrices B (batch_size x K x N)
 * @param C Output batch C (batch_size x M x N)
 * @param batch_size Брой matrices в batch
 * @param M, K, N Размери на матриците
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharBatchMatmulF32(const float* A, const float* B, float* C,
                              int batch_size, int M, int K, int N);

// ================================
// Утилити и информация
// ================================

/**
 * Получава версията на kernels
 * @param major Major версия
 * @param minor Minor версия  
 * @param patch Patch версия
 */
void ZharGetVersion(int* major, int* minor, int* patch);

/**
 * Получава информация за threading capabilities
 * @param max_threads Максимален брой threads
 * @param is_openmp_enabled Дали OpenMP е активно
 */
void ZharGetThreadingInfo(int* max_threads, int* is_openmp_enabled);

/**
 * Задава брой threads за parallel операции
 * @param num_threads Желан брой threads (0 = auto)
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharSetNumThreads(int num_threads);

/**
 * Конвертира error код в текстово описание
 * @param status Error код
 * @return String описание на грешката
 */
const char* ZharGetStatusString(ZharStatus status);

// ================================
// Safe Operations с RAII
// ================================

/**
 * Safe матрично умножение с автоматично overlap detection
 * @param A, B, C Матрици (същите параметри като ZharMatmulF32)
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharSafeMatmulF32(const float* A, const float* B, float* C,
                             int M, int K, int N);

/**
 * Safe batch матрично умножение с memory pool management
 * @param A, B, C Batch matrices (същите параметри като ZharBatchMatmulF32)  
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharSafeBatchMatmulF32(const float* A, const float* B, float* C,
                                  int batch_size, int M, int K, int N);

/**
 * 2D Convolution операция
 * @param input Input tensor [input_c, input_h, input_w]
 * @param kernel Kernel weights [output_c, input_c, kernel_h, kernel_w]
 * @param output Output tensor [output_c, output_h, output_w]
 * @param input_h,input_w,input_c Input размери
 * @param kernel_h,kernel_w Kernel размери
 * @param output_c Брой output channels
 * @param stride_h,stride_w Stride стойности
 * @param pad_h,pad_w Padding стойности
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharConv2DF32(const float* input, const float* kernel, float* output,
                         int input_h, int input_w, int input_c,
                         int kernel_h, int kernel_w, int output_c,
                         int stride_h, int stride_w,
                         int pad_h, int pad_w);

// ================================
// ЖАР VM Integration Functions
// ================================

/**
 * ЖАР-optimized number operations
 */

/**
 * ЖАР Number array processing с automatic type detection
 * @param numbers Array of ЖАР numbers (mixed int/float)
 * @param types Array of type indicators (0=int, 1=float)
 * @param output Unified float output
 * @param count Брой numbers
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharProcessNumberArray(const void* numbers, int count, void* output);

/**
 * ЖАР String operations acceleration
 * @param str ЖАР string
 * @param length String length
 * @param output Output buffer
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharStringOperations(const char* str, int length, char* output);

/**
 * ЖАР List acceleration за common operations
 * @param items Array of list items
 * @param count Брой items
 * @param output Output array
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharListAcceleration(const void** items, int count, void** output);

/**
 * ЖАР VM opcode acceleration mapping
 * @param opcode_data ЖАР VM opcode data
 * @param opcode_size Data size
 * @param result Result storage
 * @return ZHAR_SUCCESS ако operation е accelerated
 */
ZharStatus ZharVMOpcodeAccel(const void* opcode_data, int opcode_size, void* result);

// ================================
// ЖАР Performance Profiling  
// ================================

/**
 * Започва performance измерване за ЖАР operations
 */
void ZharPerfBegin();

/**
 * Завършва performance измерване
 * @param operation_name Име на операцията
 */
void ZharPerfEnd(const char* operation_name);

/**
 * Получава performance statistics
 * @param operation_name Име на операцията 
 * @return Average time в milliseconds или -1.0 при грешка
 */
double ZharGetPerfStats(const char* operation_name);

/**
 * Създава aligned buffer с RAII управление
 * @param size Размер в bytes
 * @param alignment Memory alignment (default 32)
 * @return Pointer към buffer или NULL при грешка
 */
void* ZharCreateAlignedBuffer(size_t size, size_t alignment);

/**
 * Освобождава aligned buffer
 * @param ptr Pointer създаден с ZharCreateAlignedBuffer
 */
void ZharFreeAlignedBuffer(void* ptr);

/**
 * Получава статистики за memory pools
 * @param small_available Брой налични малки buffers
 * @param medium_available Брой налични средни buffers
 * @param large_available Брой налични големи buffers
 * @return ZHAR_SUCCESS при успех
 */
ZharStatus ZharGetMemoryStats(int* small_available, int* medium_available, int* large_available);

/**
 * ЖАР-optimized memory management за VM operations
 * @param heap_size Size of ЖАР VM heap
 */
void ZharInitVMMemoryIntegration(size_t heap_size);

/**
 * Notification за ЖАР GC cycles
 */
void ZharNotifyGCCycle();

#ifdef __cplusplus
}
#endif

#endif // ZHAR_KERNELS_H