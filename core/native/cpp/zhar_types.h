#ifndef ZHAR_TYPES_H
#define ZHAR_TYPES_H

#include <string>
#include <vector>
#include <unordered_map>
#include <variant>
#include <memory>
#include <functional>

namespace zhar {

// Основни типове за Zhar стойности
using ZharInt = int64_t;
using ZharFloat = double;
using ZharString = std::string;
using ZharBool = bool;

// Forward declarations
class ZharObject;
class ZharFunction;
class ZharClass;
class ZharList;
class ZharDict;

// Variant type за всички Zhar стойности
using ZharValue = std::variant<
    std::nullptr_t,
    ZharBool,
    ZharInt,
    ZharFloat,
    ZharString,
    std::shared_ptr<ZharList>,
    std::shared_ptr<ZharDict>,
    std::shared_ptr<ZharObject>,
    std::shared_ptr<ZharFunction>,
    std::shared_ptr<ZharClass>
>;

// Type tags за runtime type checking
enum class ZharType {
    NIL,
    BOOL,
    INT,
    FLOAT,
    STRING,
    LIST,
    DICT,
    OBJECT,
    FUNCTION,
    CLASS
};

// Utility functions
std::string type_name(const ZharValue& value);
ZharType get_type(const ZharValue& value);
bool is_truthy(const ZharValue& value);
std::string to_string(const ZharValue& value);

// Error types
class ZharError : public std::exception {
protected:
    std::string message_;
    std::string type_;
    std::vector<std::string> stack_trace_;
    
public:
    ZharError(const std::string& type, const std::string& message) 
        : message_(message), type_(type) {}
    
    const char* what() const noexcept override { return message_.c_str(); }
    const std::string& type() const { return type_; }
    const std::string& message() const { return message_; }
    const std::vector<std::string>& stack_trace() const { return stack_trace_; }
    
    void add_stack_frame(const std::string& frame) {
        stack_trace_.push_back(frame);
    }
};

class ZharRuntimeError : public ZharError {
public:
    ZharRuntimeError(const std::string& message) 
        : ZharError("ZharRuntimeError", message) {}
};

class ZharTypeError : public ZharError {
public:
    ZharTypeError(const std::string& message) 
        : ZharError("ZharTypeError", message) {}
};

class ZharIndexError : public ZharError {
public:
    ZharIndexError(const std::string& message) 
        : ZharError("ZharIndexError", message) {}
};

class ZharNameError : public ZharError {
public:
    ZharNameError(const std::string& message) 
        : ZharError("ZharNameError", message) {}
};

class ZharKeyError : public ZharError {
public:
    ZharKeyError(const std::string& message) 
        : ZharError("ZharKeyError", message) {}
};

// Collection types
class ZharList {
private:
    std::vector<ZharValue> items_;
    
public:
    ZharList() = default;
    ZharList(const std::vector<ZharValue>& items) : items_(items) {}
    
    size_t size() const { return items_.size(); }
    bool empty() const { return items_.empty(); }
    
    const std::vector<ZharValue>& items() const { return items_; }
    
    ZharValue& operator[](size_t index) { return items_[index]; }
    const ZharValue& operator[](size_t index) const { return items_[index]; }
    
    ZharValue& at(size_t index) {
        if (index >= items_.size()) {
            throw ZharIndexError("List index out of range: " + std::to_string(index));
        }
        return items_[index];
    }
    
    const ZharValue& at(size_t index) const {
        if (index >= items_.size()) {
            throw ZharIndexError("List index out of range: " + std::to_string(index));
        }
        return items_[index];
    }
    
    void push_back(const ZharValue& value) { items_.push_back(value); }
    void pop_back() { if (!items_.empty()) items_.pop_back(); }
    
    auto begin() { return items_.begin(); }
    auto end() { return items_.end(); }
    auto begin() const { return items_.begin(); }
    auto end() const { return items_.end(); }
    
    std::vector<ZharValue>& raw() { return items_; }
    const std::vector<ZharValue>& raw() const { return items_; }
};

class ZharDict {
private:
    std::unordered_map<std::string, ZharValue> items_;
    
public:
    ZharDict() = default;
    ZharDict(const std::unordered_map<std::string, ZharValue>& items) : items_(items) {}
    
    size_t size() const { return items_.size(); }
    bool empty() const { return items_.empty(); }
    
    ZharValue& operator[](const std::string& key) { return items_[key]; }
    
    ZharValue& at(const std::string& key) {
        auto it = items_.find(key);
        if (it == items_.end()) {
            throw ZharKeyError("Key not found: " + key);
        }
        return it->second;
    }
    
    const ZharValue& at(const std::string& key) const {
        auto it = items_.find(key);
        if (it == items_.end()) {
            throw ZharKeyError("Key not found: " + key);
        }
        return it->second;
    }
    
    bool has_key(const std::string& key) const {
        return items_.find(key) != items_.end();
    }
    
    void erase(const std::string& key) { items_.erase(key); }
    
    std::vector<std::string> keys() const {
        std::vector<std::string> result;
        for (const auto& pair : items_) {
            result.push_back(pair.first);
        }
        return result;
    }
    
    auto begin() { return items_.begin(); }
    auto end() { return items_.end(); }
    auto begin() const { return items_.begin(); }
    auto end() const { return items_.end(); }
    
    std::unordered_map<std::string, ZharValue>& raw() { return items_; }
    const std::unordered_map<std::string, ZharValue>& raw() const { return items_; }
};

// Native function type
using NativeFunction = std::function<ZharValue(const std::vector<ZharValue>&)>;

} // namespace zhar

#endif // ZHAR_TYPES_H