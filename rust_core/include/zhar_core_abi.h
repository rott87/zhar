#include <cstdarg>
#include <cstdint>
#include <cstdlib>
#include <ostream>
#include <new>

constexpr static const uint32_t CORE_API_VERSION = 3;

/// Дали логването е активирано
///
/// В debug builds: true
/// В release builds: false
constexpr static const bool ENABLE_LOGGING = true;

constexpr static const bool ENABLE_LOGGING = false;

/// Дали debug assertions са активирани в VM
///
/// Активира се само с feature flag "debug-vm"
constexpr static const bool ENABLE_VM_DEBUG = true;

constexpr static const bool ENABLE_VM_DEBUG = false;
