// -*- coding: utf-8 -*-
// core/native/cpp/zhar_advanced_optimizations_c.cpp
// ЖАР C++ Advanced Optimizations - C API Implementation

#include "zhar_advanced_optimizations_c.h"
#include "zhar_advanced_optimizations.h"
#include <cstring>
#include <sstream>
#include <iomanip>

extern "C" {

// ============================================================================
// Advanced SIMD Operations C API
// ============================================================================

void* ZharCreateAdvancedSIMD() {
    try {
        return new zhar::AdvancedSIMD();
    } catch (...) {
        return nullptr;
    }
}

void ZharDestroyAdvancedSIMD(void* simd) {
    if (simd) {
        delete static_cast<zhar::AdvancedSIMD*>(simd);
    }
}

ZharStatus ZharSIMDVectorAddF64(void* simd, const double* a, const double* b, double* result, size_t len) {
    if (!simd || !a || !b || !result || len == 0) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    
    try {
        zhar::AdvancedSIMD* simd_ptr = static_cast<zhar::AdvancedSIMD*>(simd);
        std::vector<double> vec_a(a, a + len);
        std::vector<double> vec_b(b, b + len);
        std::vector<double> vec_result = simd_ptr->vector_add_f64(vec_a, vec_b);
        
        std::memcpy(result, vec_result.data(), len * sizeof(double));
        return ZHAR_SUCCESS;
    } catch (...) {
        return ZHAR_ERROR_RUNTIME_ERROR;
    }
}

ZharStatus ZharSIMDVectorMulF64(void* simd, const double* a, const double* b, double* result, size_t len) {
    if (!simd || !a || !b || !result || len == 0) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    
    try {
        zhar::AdvancedSIMD* simd_ptr = static_cast<zhar::AdvancedSIMD*>(simd);
        std::vector<double> vec_a(a, a + len);
        std::vector<double> vec_b(b, b + len);
        std::vector<double> vec_result = simd_ptr->vector_mul_f64(vec_a, vec_b);
        
        std::memcpy(result, vec_result.data(), len * sizeof(double));
        return ZHAR_SUCCESS;
    } catch (...) {
        return ZHAR_ERROR_RUNTIME_ERROR;
    }
}

ZharStatus ZharSIMDDotProductF64(void* simd, const double* a, const double* b, size_t len, double* result) {
    if (!simd || !a || !b || !result || len == 0) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    
    try {
        zhar::AdvancedSIMD* simd_ptr = static_cast<zhar::AdvancedSIMD*>(simd);
        std::vector<double> vec_a(a, a + len);
        std::vector<double> vec_b(b, b + len);
        *result = simd_ptr->dot_product_f64(vec_a, vec_b);
        return ZHAR_SUCCESS;
    } catch (...) {
        return ZHAR_ERROR_RUNTIME_ERROR;
    }
}

ZharStatus ZharSIMDGetCapabilities(void* simd, int* avx2, int* avx512, int* sse4) {
    if (!simd) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    
    try {
        zhar::AdvancedSIMD* simd_ptr = static_cast<zhar::AdvancedSIMD*>(simd);
        if (avx2) *avx2 = simd_ptr->avx2_available() ? 1 : 0;
        if (avx512) *avx512 = simd_ptr->avx512_available() ? 1 : 0;
        if (sse4) *sse4 = simd_ptr->sse4_available() ? 1 : 0;
        return ZHAR_SUCCESS;
    } catch (...) {
        return ZHAR_ERROR_RUNTIME_ERROR;
    }
}

// ============================================================================
// Advanced Optimizer C API
// ============================================================================

void* ZharCreateAdvancedOptimizer() {
    try {
        return new zhar::AdvancedOptimizer();
    } catch (...) {
        return nullptr;
    }
}

void ZharDestroyAdvancedOptimizer(void* optimizer) {
    if (optimizer) {
        delete static_cast<zhar::AdvancedOptimizer*>(optimizer);
    }
}

ZharStatus ZharOptimizerGetStats(void* optimizer, char* stats, size_t stats_size) {
    if (!optimizer || !stats || stats_size == 0) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    
    try {
        zhar::AdvancedOptimizer* opt_ptr = static_cast<zhar::AdvancedOptimizer*>(optimizer);
        auto stats_map = opt_ptr->get_stats();
        
        // Convert to JSON-like string
        std::ostringstream oss;
        oss << "{";
        bool first = true;
        for (const auto& [key, value] : stats_map) {
            if (!first) oss << ",";
            oss << "\"" << key << "\":\"" << value << "\"";
            first = false;
        }
        oss << "}";
        
        std::string stats_str = oss.str();
        if (stats_str.size() >= stats_size) {
            return ZHAR_ERROR_INVALID_PARAMS; // Buffer too small
        }
        
        std::strncpy(stats, stats_str.c_str(), stats_size - 1);
        stats[stats_size - 1] = '\0';
        return ZHAR_SUCCESS;
    } catch (...) {
        return ZHAR_ERROR_RUNTIME_ERROR;
    }
}

ZharStatus ZharOptimizerSetEnabled(void* optimizer, int enabled) {
    if (!optimizer) {
        return ZHAR_ERROR_NULL_POINTER;
    }
    
    try {
        zhar::AdvancedOptimizer* opt_ptr = static_cast<zhar::AdvancedOptimizer*>(optimizer);
        opt_ptr->set_enabled(enabled != 0);
        return ZHAR_SUCCESS;
    } catch (...) {
        return ZHAR_ERROR_RUNTIME_ERROR;
    }
}

void* ZharOptimizerGetSIMD(void* optimizer) {
    if (!optimizer) {
        return nullptr;
    }
    
    try {
        zhar::AdvancedOptimizer* opt_ptr = static_cast<zhar::AdvancedOptimizer*>(optimizer);
        return &opt_ptr->simd();
    } catch (...) {
        return nullptr;
    }
}

} // extern "C"

