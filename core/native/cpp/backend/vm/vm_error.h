/**
 * ЖАР C++ Core v2 - VM Error Handling
 * 
 * Стандартизирани error типове и helper функции за VM
 */

#ifndef ZHAR_VM_ERROR_H
#define ZHAR_VM_ERROR_H

#include <stdexcept>
#include <string>
#include <sstream>

namespace zhar {
namespace backend {

/**
 * VM Error типове
 */
enum class VMErrorType {
    RUNTIME_ERROR,      // Обща runtime грешка
    TYPE_ERROR,         // Типова грешка
    STACK_ERROR,        // Stack underflow/overflow
    VARIABLE_ERROR,     // Променлива не е намерена
    FUNCTION_ERROR,     // Функция не е намерена
    ARGUMENT_ERROR,     // Невалидни аргументи
    MEMORY_ERROR,       // Memory грешка
    PARALLEL_ERROR      // Паралелна изпълнение грешка
};

/**
 * VM Exception клас
 */
class VMException : public std::runtime_error {
public:
    VMErrorType error_type;
    std::string context;
    uint32_t line;
    uint32_t column;
    
    VMException(VMErrorType type, const std::string& message, 
                const std::string& ctx = "", 
                uint32_t ln = 0, uint32_t col = 0)
        : std::runtime_error(message)
        , error_type(type)
        , context(ctx)
        , line(ln)
        , column(col)
    {}
    
    std::string full_message() const {
        std::ostringstream oss;
        oss << "[" << error_type_to_string(error_type) << "] ";
        if (!context.empty()) {
            oss << context << ": ";
        }
        oss << what();
        if (line > 0) {
            oss << " (line " << line;
            if (column > 0) {
                oss << ", column " << column;
            }
            oss << ")";
        }
        return oss.str();
    }
    
private:
    static std::string error_type_to_string(VMErrorType type) {
        switch (type) {
            case VMErrorType::RUNTIME_ERROR: return "RuntimeError";
            case VMErrorType::TYPE_ERROR: return "TypeError";
            case VMErrorType::STACK_ERROR: return "StackError";
            case VMErrorType::VARIABLE_ERROR: return "VariableError";
            case VMErrorType::FUNCTION_ERROR: return "FunctionError";
            case VMErrorType::ARGUMENT_ERROR: return "ArgumentError";
            case VMErrorType::MEMORY_ERROR: return "MemoryError";
            case VMErrorType::PARALLEL_ERROR: return "ParallelError";
            default: return "UnknownError";
        }
    }
};

/**
 * Helper функции за създаване на errors
 */
namespace vm_error {

inline VMException runtime_error(const std::string& message, 
                                 const std::string& context = "") {
    return VMException(VMErrorType::RUNTIME_ERROR, message, context);
}

inline VMException type_error(const std::string& message,
                              const std::string& context = "") {
    return VMException(VMErrorType::TYPE_ERROR, message, context);
}

inline VMException stack_error(const std::string& message,
                               const std::string& context = "") {
    return VMException(VMErrorType::STACK_ERROR, message, context);
}

inline VMException variable_error(const std::string& var_name) {
    return VMException(VMErrorType::VARIABLE_ERROR, 
                      "Променлива '" + var_name + "' не е намерена");
}

inline VMException function_error(const std::string& func_name) {
    return VMException(VMErrorType::FUNCTION_ERROR,
                      "Функция '" + func_name + "' не е намерена");
}

inline VMException argument_error(const std::string& message,
                                  const std::string& func_name = "") {
    std::string context = func_name.empty() ? "" : "в " + func_name + "()";
    return VMException(VMErrorType::ARGUMENT_ERROR, message, context);
}

inline VMException memory_error(const std::string& message) {
    return VMException(VMErrorType::MEMORY_ERROR, message);
}

inline VMException parallel_error(const std::string& message) {
    return VMException(VMErrorType::PARALLEL_ERROR, message);
}

} // namespace vm_error

} // namespace backend
} // namespace zhar

#endif // ZHAR_VM_ERROR_H

