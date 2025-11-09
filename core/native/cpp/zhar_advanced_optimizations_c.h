// -*- coding: utf-8 -*-
// core/native/cpp/zhar_advanced_optimizations_c.h
// ЖАР C++ Advanced Optimizations - C API

#ifndef ZHAR_ADVANCED_OPTIMIZATIONS_C_H
#define ZHAR_ADVANCED_OPTIMIZATIONS_C_H

#include "zhar_kernels.h"
#include <cstddef>
#include <cstdint>

#ifdef __cplusplus
extern "C" {
#endif

// ============================================================================
// Advanced SIMD Operations
// ============================================================================

/**
 * Create AdvancedSIMD instance
 * @return Pointer to AdvancedSIMD instance or NULL on error
 */
void* ZharCreateAdvancedSIMD();

/**
 * Destroy AdvancedSIMD instance
 * @param simd Pointer to AdvancedSIMD instance
 */
void ZharDestroyAdvancedSIMD(void* simd);

/**
 * Vector addition (f64)
 * @param simd AdvancedSIMD instance
 * @param a First vector
 * @param b Second vector
 * @param result Output vector
 * @param len Length of vectors
 * @return ZHAR_SUCCESS on success
 */
ZharStatus ZharSIMDVectorAddF64(void* simd, const double* a, const double* b, double* result, size_t len);

/**
 * Vector multiplication (f64)
 * @param simd AdvancedSIMD instance
 * @param a First vector
 * @param b Second vector
 * @param result Output vector
 * @param len Length of vectors
 * @return ZHAR_SUCCESS on success
 */
ZharStatus ZharSIMDVectorMulF64(void* simd, const double* a, const double* b, double* result, size_t len);

/**
 * Dot product (f64)
 * @param simd AdvancedSIMD instance
 * @param a First vector
 * @param b Second vector
 * @param len Length of vectors
 * @param result Output dot product
 * @return ZHAR_SUCCESS on success
 */
ZharStatus ZharSIMDDotProductF64(void* simd, const double* a, const double* b, size_t len, double* result);

/**
 * Get SIMD capabilities
 * @param simd AdvancedSIMD instance
 * @param avx2 Output: AVX2 available
 * @param avx512 Output: AVX-512 available
 * @param sse4 Output: SSE4 available
 * @return ZHAR_SUCCESS on success
 */
ZharStatus ZharSIMDGetCapabilities(void* simd, int* avx2, int* avx512, int* sse4);

// ============================================================================
// Advanced Optimizer
// ============================================================================

/**
 * Create AdvancedOptimizer instance
 * @return Pointer to AdvancedOptimizer instance or NULL on error
 */
void* ZharCreateAdvancedOptimizer();

/**
 * Destroy AdvancedOptimizer instance
 * @param optimizer Pointer to AdvancedOptimizer instance
 */
void ZharDestroyAdvancedOptimizer(void* optimizer);

/**
 * Get optimizer statistics
 * @param optimizer AdvancedOptimizer instance
 * @param stats Output buffer for statistics (JSON format)
 * @param stats_size Size of stats buffer
 * @return ZHAR_SUCCESS on success
 */
ZharStatus ZharOptimizerGetStats(void* optimizer, char* stats, size_t stats_size);

/**
 * Enable/disable optimizations
 * @param optimizer AdvancedOptimizer instance
 * @param enabled 1 to enable, 0 to disable
 * @return ZHAR_SUCCESS on success
 */
ZharStatus ZharOptimizerSetEnabled(void* optimizer, int enabled);

/**
 * Get SIMD instance from optimizer
 * @param optimizer AdvancedOptimizer instance
 * @return Pointer to AdvancedSIMD instance or NULL on error
 */
void* ZharOptimizerGetSIMD(void* optimizer);

#ifdef __cplusplus
}
#endif

#endif // ZHAR_ADVANCED_OPTIMIZATIONS_C_H

