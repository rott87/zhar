/**
 * Адаптер между v1 и v3
 * 
 * Позволява на стария v1 код да използва v3 функционалност
 */

#ifndef ZHAR_V1_TO_V3_ADAPTER_H
#define ZHAR_V1_TO_V3_ADAPTER_H

// v1 може да има различни интерфейси
// Този адаптер ги обвива в v3 функционалност

namespace zhar {
namespace adapters {

/**
 * Адаптер за v1 → v3 миграция
 */
class V1ToV3Adapter {
public:
    // v1-style API (ако има такъв)
    // Може да се обвива в v3 имплементация
    
    // Пример: ако v1 има kernel функции
    static void v1_kernel_wrapper() {
        // Използва v3 имплементация
        // Засега остава празно, тъй като v1 може да няма такъв интерфейс
    }
};

} // namespace adapters
} // namespace zhar

#endif // ZHAR_V1_TO_V3_ADAPTER_H


