/**
 * Адаптер между v2 и v3
 * 
 * Позволява на стария v2 код да използва v3 функционалност
 * без нарушаване на обратна съвместимост
 */

#ifndef ZHAR_V2_TO_V3_ADAPTER_H
#define ZHAR_V2_TO_V3_ADAPTER_H

#include "../zhar_cpp_core.h"  // v2 API
#include "../v3/include/zhar/v3/compiler.h"

namespace zhar {
namespace adapters {

/**
 * Адаптер който обвива v3 Compiler в v2 интерфейс
 */
class V2ToV3Adapter {
public:
    // v2-style API
    static int64_t vector_sum_i64(const int64_t* data, size_t len) {
        // Може да използва v3 имплементацията
        return ::zhar::zhar_vector_sum_i64(data, len);  // Засега използва v2
    }
    
    static double vector_sum_f64(const double* data, size_t len) {
        return ::zhar::zhar_vector_sum_f64(data, len);
    }
    
    // v3-style API (за бъдещо разширение)
    static std::expected<v3::Program, Error> compile_v3(const std::string& source) {
        v3::Compiler compiler;
        auto result = compiler.compile(source);
        if (result.has_value()) {
            return v3::Program(result.value());
        }
        return std::unexpected(result.error());
    }
};

} // namespace adapters
} // namespace zhar

#endif // ZHAR_V2_TO_V3_ADAPTER_H


