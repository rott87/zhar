/**
 * ЖАР C++ Core v2 - C++ Wrapper API
 * 
 * Modern C++ API за embedding на ЖАР в C++ приложения
 * 
 * Използване:
 *   zhar::Engine engine;
 *   auto result = engine.eval("печат(42)");
 *   if (result.has_value()) {
 *       std::cout << result.value() << std::endl;
 *   }
 */

#ifndef ZHAR_CPP_WRAPPER_H
#define ZHAR_CPP_WRAPPER_H

#include <string>
#include <vector>
#include <memory>
#include <optional>
#include <variant>
#include <thread>
#include "../backend/vm/vm.h"
#include "../backend/vm/vm_parallel.h"
#include "../ir/zir/zir.h"

namespace zhar {

// Forward declarations
namespace frontend {
    class Compiler;
}

// Custom expected type for C++20 compatibility (std::expected is C++23)
namespace detail {
    template<typename E>
    class unexpected {
        E err;
    public:
        unexpected(const E& e) : err(e) {}
        unexpected(E&& e) : err(std::move(e)) {}
        const E& error() const { return err; }
    };
    
    template<typename T, typename E>
    class expected {
        std::variant<T, E> data;
    public:
        expected(T&& t) : data(std::forward<T>(t)) {}
        expected(const T& t) : data(t) {}
        expected(const unexpected<E>& u) : data(u.error()) {}
        expected(unexpected<E>&& u) : data(std::move(u.error())) {}
        bool has_value() const { return std::holds_alternative<T>(data); }
        T& value() { return std::get<T>(data); }
        const T& value() const { return std::get<T>(data); }
        E& error() { return std::get<E>(data); }
        const E& error() const { return std::get<E>(data); }
        T* operator->() { return &std::get<T>(data); }
        const T* operator->() const { return &std::get<T>(data); }
        T& operator*() { return std::get<T>(data); }
        const T& operator*() const { return std::get<T>(data); }
    };
    
    template<typename E>
    unexpected(E) -> unexpected<E>;
}

/**
 * Value wrapper за C++ API
 * 
 * Типобезопасна обвивка около VM Value
 */
class Value {
public:
    enum class Type {
        Null,
        Number,
        String,
        Boolean
    };
    
    Value() : type_(Type::Null), number_(0.0) {}
    explicit Value(double n) : type_(Type::Number), number_(n) {}
    explicit Value(const std::string& s) : type_(Type::String), string_(s) {}
    explicit Value(bool b) : type_(Type::Boolean), boolean_(b) {}
    
    // Copy/move
    Value(const Value&) = default;
    Value& operator=(const Value&) = default;
    Value(Value&&) = default;
    Value& operator=(Value&&) = default;
    
    // Type queries
    Type type() const { return type_; }
    bool is_null() const { return type_ == Type::Null; }
    bool is_number() const { return type_ == Type::Number; }
    bool is_string() const { return type_ == Type::String; }
    bool is_boolean() const { return type_ == Type::Boolean; }
    
    // Value accessors
    double as_number() const {
        if (type_ != Type::Number) return 0.0;
        return number_;
    }
    
    std::string as_string() const {
        if (type_ == Type::String) return string_;
        if (type_ == Type::Number) return std::to_string(number_);
        if (type_ == Type::Boolean) return boolean_ ? "истина" : "лъжа";
        return "null";
    }
    
    bool as_boolean() const {
        if (type_ == Type::Boolean) return boolean_;
        if (type_ == Type::Number) return number_ != 0.0;
        if (type_ == Type::String) return !string_.empty();
        return false;
    }
    
    // Conversion from VM Value
    static Value from_vm_value(const backend::Value& vm_value);
    
    // Conversion to VM Value
    backend::Value to_vm_value() const;
    
    // String representation
    std::string to_string() const {
        return as_string();
    }
    
private:
    Type type_;
    union {
        double number_;
        bool boolean_;
    };
    std::string string_;  // Outside union for non-trivial type
};

/**
 * Module - компилиран ЖАР модул
 * 
 * Представлява компилиран ZIR програма, която може да се изпълнява многократно
 */
class Module {
public:
    // Compile source code to module
    static detail::expected<Module, std::string> compile(const std::string& source);
    
    // Execute module
    detail::expected<Value, std::string> execute();
    
    // Execute with custom VM
    detail::expected<Value, std::string> execute_with(backend::VM& vm);
    
    // Get compiled ZIR program
    const ir::ZirProgram& zir_program() const { return zir_program_; }
    
private:
    Module(ir::ZirProgram zir) : zir_program_(std::move(zir)) {}
    
    ir::ZirProgram zir_program_;
};

/**
 * Engine - основен интерфейс за изпълнение на ЖАР код
 * 
 * Поддържа:
 * - Компилиране и изпълнение на код
 * - Управление на глобални променливи
 * - Паралелно изпълнение (ако се използва ParallelEngine)
 */
class Engine {
public:
    Engine();
    ~Engine();
    
    // Non-copyable
    Engine(const Engine&) = delete;
    Engine& operator=(const Engine&) = delete;
    
    // Moveable
    Engine(Engine&&) = default;
    Engine& operator=(Engine&&) = default;
    
    /**
     * Evaluate ЖАР source code
     * 
     * @param source Source code to execute
     * @return Result value or error message
     */
    detail::expected<Value, std::string> eval(const std::string& source);
    
    /**
     * Evaluate ЖАР source code with custom VM
     * 
     * @param source Source code to execute
     * @param vm Custom VM instance
     * @return Result value or error message
     */
    detail::expected<Value, std::string> eval_with(const std::string& source, backend::VM& vm);
    
    /**
     * Set global variable
     */
    void set_global(const std::string& name, const Value& value);
    
    /**
     * Get global variable
     */
    std::optional<Value> get_global(const std::string& name) const;
    
    /**
     * Get underlying VM (for advanced usage)
     */
    backend::VM& vm() { return *vm_; }
    const backend::VM& vm() const { return *vm_; }
    
protected:
    std::unique_ptr<backend::VM> vm_;
    // Note: Compiler is not used currently, created on-demand in compile()
    // std::unique_ptr<frontend::Compiler> compiler_;
};

/**
 * ParallelEngine - Engine с поддръжка за паралелно изпълнение
 * 
 * Разширява Engine с възможности за паралелни задачи и канали
 */
class ParallelEngine : public Engine {
public:
    explicit ParallelEngine(size_t num_workers = std::thread::hardware_concurrency());
    ~ParallelEngine();
    
    /**
     * Get underlying ParallelVM
     */
    backend::ParallelVM& parallel_vm() {
        return static_cast<backend::ParallelVM&>(*vm_);
    }
    
    /**
     * Wait for all parallel tasks to complete
     */
    void wait_all_tasks() {
        parallel_vm().wait_all_tasks();
    }
    
    /**
     * Get thread pool statistics
     */
    backend::ParallelVM::ThreadPoolStats get_stats() {
        return parallel_vm().get_thread_pool_stats();
    }
};

} // namespace zhar

#endif // ZHAR_CPP_WRAPPER_H

