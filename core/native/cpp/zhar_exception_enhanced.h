#ifndef ZHAR_EXCEPTION_ENHANCED_H
#define ZHAR_EXCEPTION_ENHANCED_H

#include "zhar_types.h"
#include <string>
#include <vector>
#include <memory>
#include <chrono>
#include <sstream>
#include <iomanip>

namespace zhar {

// Stack frame information for debugging
struct StackFrame {
    std::string function_name;      // Function/method name
    std::string file_name;          // Source file
    size_t line_number;             // Line number
    size_t column_number;           // Column number
    std::string source_line;        // Actual source code line
    std::unordered_map<std::string, ZharValue> local_vars;  // Local variables at time of error
    
    StackFrame(const std::string& func, const std::string& file, 
               size_t line, size_t col = 0, const std::string& source = "")
        : function_name(func), file_name(file), line_number(line), 
          column_number(col), source_line(source) {}
};

// Enhanced stack trace with detailed context
class ZharStackTrace {
private:
    std::vector<StackFrame> frames_;
    std::chrono::system_clock::time_point timestamp_;
    
public:
    ZharStackTrace() : timestamp_(std::chrono::system_clock::now()) {}
    
    void push_frame(const StackFrame& frame) {
        frames_.push_back(frame);
    }
    
    void pop_frame() {
        if (!frames_.empty()) {
            frames_.pop_back();
        }
    }
    
    const std::vector<StackFrame>& frames() const { return frames_; }
    
    size_t depth() const { return frames_.size(); }
    
    std::string to_string(bool include_vars = true) const {
        std::stringstream ss;
        
        // Header with timestamp
        auto time_t = std::chrono::system_clock::to_time_t(timestamp_);
        ss << "🔥 ZHAR STACK TRACE (Време: " 
           << std::put_time(std::localtime(&time_t), "%Y-%m-%d %H:%M:%S") << ")\n";
        ss << "═══════════════════════════════════════════════════\n";
        
        for (int i = static_cast<int>(frames_.size()) - 1; i >= 0; --i) {
            const auto& frame = frames_[i];
            
            ss << "📍 Кадър " << (frames_.size() - i) << ": " << frame.function_name << "()\n";
            ss << "   📁 Файл: " << frame.file_name << ":" << frame.line_number;
            if (frame.column_number > 0) {
                ss << ":" << frame.column_number;
            }
            ss << "\n";
            
            if (!frame.source_line.empty()) {
                ss << "   📝 Код: " << frame.source_line << "\n";
            }
            
            if (include_vars && !frame.local_vars.empty()) {
                ss << "   🔧 Локални променливи:\n";
                for (const auto& [name, value] : frame.local_vars) {
                    ss << "     • " << name << " = " << value_to_string(value) << "\n";
                }
            }
            
            if (i > 0) ss << "   ⬇️\n";
        }
        
        return ss.str();
    }
    
private:
    std::string value_to_string(const ZharValue& value) const {
        return std::visit([](const auto& v) -> std::string {
            using T = std::decay_t<decltype(v)>;
            if constexpr (std::is_same_v<T, std::nullptr_t>) {
                return "null";
            } else if constexpr (std::is_same_v<T, bool>) {
                return v ? "true" : "false";
            } else if constexpr (std::is_same_v<T, long>) {
                return std::to_string(v);
            } else if constexpr (std::is_same_v<T, double>) {
                return std::to_string(v);
            } else if constexpr (std::is_same_v<T, std::string>) {
                return "\"" + v + "\"";
            } else {
                return "<обект>";
            }
        }, value);
    }
};

// Enhanced exception types with stack traces
class ZharEnhancedException : public std::exception {
protected:
    std::string message_;
    std::string bulgarian_message_;
    ZharStackTrace stack_trace_;
    std::string error_code_;
    
public:
    ZharEnhancedException(const std::string& message, 
                         const std::string& bulgarian_msg = "",
                         const std::string& code = "GENERAL")
        : message_(message), 
          bulgarian_message_(bulgarian_msg.empty() ? message : bulgarian_msg),
          error_code_(code) {}
    
    const char* what() const noexcept override {
        return message_.c_str();
    }
    
    const std::string& bulgarian_message() const { return bulgarian_message_; }
    const std::string& error_code() const { return error_code_; }
    const ZharStackTrace& stack_trace() const { return stack_trace_; }
    
    void set_stack_trace(const ZharStackTrace& trace) {
        stack_trace_ = trace;
    }
    
    virtual std::string full_error_report(bool include_vars = true) const {
        std::stringstream ss;
        ss << "❌ ГРЕШКА В ZHAR ПРОГРАМА\n";
        ss << "════════════════════════\n";
        ss << "🏷️  Тип: " << typeid(*this).name() << "\n";
        ss << "🔑 Код: " << error_code_ << "\n";
        ss << "💬 Съобщение: " << bulgarian_message_ << "\n";
        ss << "🌍 English: " << message_ << "\n\n";
        ss << stack_trace_.to_string(include_vars);
        return ss.str();
    }
};

// Specific exception types
class ZharRuntimeException : public ZharEnhancedException {
public:
    ZharRuntimeException(const std::string& msg, const std::string& bg_msg = "")
        : ZharEnhancedException(msg, bg_msg.empty() ? "Грешка по време на изпълнение: " + msg : bg_msg, "RUNTIME") {}
};

class ZharTypeException : public ZharEnhancedException {
public:
    ZharTypeException(const std::string& msg, const std::string& bg_msg = "")
        : ZharEnhancedException(msg, bg_msg.empty() ? "Грешка в типа: " + msg : bg_msg, "TYPE") {}
};

class ZharIndexException : public ZharEnhancedException {
public:
    ZharIndexException(const std::string& msg, const std::string& bg_msg = "")
        : ZharEnhancedException(msg, bg_msg.empty() ? "Грешка в индекса: " + msg : bg_msg, "INDEX") {}
};

class ZharKeyException : public ZharEnhancedException {
public:
    ZharKeyException(const std::string& msg, const std::string& bg_msg = "")
        : ZharEnhancedException(msg, bg_msg.empty() ? "Грешка в ключа: " + msg : bg_msg, "KEY") {}
};

class ZharMemoryException : public ZharEnhancedException {
public:
    ZharMemoryException(const std::string& msg, const std::string& bg_msg = "")
        : ZharEnhancedException(msg, bg_msg.empty() ? "Грешка в паметта: " + msg : bg_msg, "MEMORY") {}
};

class ZharDivisionByZeroException : public ZharEnhancedException {
public:
    ZharDivisionByZeroException(const std::string& msg = "Division by zero", 
                               const std::string& bg_msg = "")
        : ZharEnhancedException(msg, bg_msg.empty() ? "Деление на нула" : bg_msg, "DIV_ZERO") {}
};

// Exception context manager for automatic stack frame management
class ZharExceptionContext {
private:
    static thread_local ZharStackTrace* current_trace_;
    
public:
    // RAII class for automatic frame management
    class FrameGuard {
    private:
        bool active_;
        
    public:
        FrameGuard(const std::string& function_name, 
                  const std::string& file_name,
                  size_t line_number,
                  size_t column_number = 0,
                  const std::string& source_line = "")
            : active_(true) {
            
            if (current_trace_) {
                current_trace_->push_frame(StackFrame(function_name, file_name, 
                                                    line_number, column_number, source_line));
            }
        }
        
        ~FrameGuard() {
            if (active_ && current_trace_) {
                current_trace_->pop_frame();
            }
        }
        
        // Move constructor
        FrameGuard(FrameGuard&& other) noexcept : active_(other.active_) {
            other.active_ = false;
        }
        
        // No copy
        FrameGuard(const FrameGuard&) = delete;
        FrameGuard& operator=(const FrameGuard&) = delete;
        FrameGuard& operator=(FrameGuard&&) = delete;
        
        void add_local_var(const std::string& name, const ZharValue& value) {
            if (active_ && current_trace_ && !current_trace_->frames().empty()) {
                auto& frames = const_cast<std::vector<StackFrame>&>(current_trace_->frames());
                frames.back().local_vars[name] = value;
            }
        }
    };
    
    static void set_trace(ZharStackTrace* trace) {
        current_trace_ = trace;
    }
    
    static ZharStackTrace* get_trace() {
        return current_trace_;
    }
    
    static void clear_trace() {
        current_trace_ = nullptr;
    }
    
    // Enhanced exception throwing with automatic stack trace
    template<typename ExceptionType>
    static void throw_with_trace(const std::string& message, 
                                const std::string& bulgarian_message = "") {
        ExceptionType ex(message, bulgarian_message);
        
        if (current_trace_) {
            ex.set_stack_trace(*current_trace_);
        }
        
        throw ex;
    }
};

// Thread-local storage definition
thread_local ZharStackTrace* ZharExceptionContext::current_trace_ = nullptr;

// Convenience macros for exception handling
#define ZHAR_FRAME_GUARD(func_name) \
    ZharStackTrace trace_instance; \
    ZharExceptionContext::set_trace(&trace_instance); \
    ZharExceptionContext::FrameGuard frame_guard(func_name, __FILE__, __LINE__)

#define ZHAR_NESTED_FRAME_GUARD(func_name) \
    ZharExceptionContext::FrameGuard frame_guard(func_name, __FILE__, __LINE__)

#define ZHAR_ADD_LOCAL_VAR(name, value) \
    frame_guard.add_local_var(name, value)

#define ZHAR_THROW_RUNTIME(msg, bg_msg) \
    ZharExceptionContext::throw_with_trace<ZharRuntimeException>(msg, bg_msg)

#define ZHAR_THROW_TYPE(msg, bg_msg) \
    ZharExceptionContext::throw_with_trace<ZharTypeException>(msg, bg_msg)

#define ZHAR_THROW_INDEX(msg, bg_msg) \
    ZharExceptionContext::throw_with_trace<ZharIndexException>(msg, bg_msg)

#define ZHAR_THROW_KEY(msg, bg_msg) \
    ZharExceptionContext::throw_with_trace<ZharKeyException>(msg, bg_msg)

// Try-catch-finally emulation
class ZharTryCatchFinally {
private:
    std::function<void()> finally_block_;
    
public:
    explicit ZharTryCatchFinally(std::function<void()> finally) : finally_block_(finally) {}
    
    ~ZharTryCatchFinally() {
        if (finally_block_) {
            try {
                finally_block_();
            } catch (...) {
                // Ignore exceptions in finally block
            }
        }
    }
    
    template<typename TryBlock, typename CatchBlock>
    void execute(TryBlock try_block, CatchBlock catch_block) {
        try {
            try_block();
        } catch (const ZharEnhancedException& e) {
            catch_block(e);
        } catch (const std::exception& e) {
            ZharRuntimeException zhar_ex(e.what(), "Неочаквана системна грешка: " + std::string(e.what()));
            catch_block(zhar_ex);
        }
    }
};

#define ZHAR_TRY_CATCH_FINALLY(try_block, catch_block, finally_block) \
    do { \
        ZharTryCatchFinally tcf(finally_block); \
        tcf.execute(try_block, catch_block); \
    } while(0)

} // namespace zhar

#endif // ZHAR_EXCEPTION_ENHANCED_H