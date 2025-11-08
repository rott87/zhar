#ifndef ZHAR_OBJECT_H
#define ZHAR_OBJECT_H

#include "zhar_types.h"
#include <stdexcept>
#include <unordered_map>
#include <memory>

namespace zhar {

// Forward declarations
class ZharVM;
class Code;

// Base object class for Zhar objects
class ZharObject {
private:
    std::string class_name_;
    std::unordered_map<std::string, ZharValue> attributes_;
    
public:
    ZharObject(const std::string& class_name) : class_name_(class_name) {}
    
    const std::string& class_name() const { return class_name_; }
    
    // Attribute management
    bool has_attribute(const std::string& name) const {
        return attributes_.find(name) != attributes_.end();
    }
    
    ZharValue get_attribute(const std::string& name) const {
        auto it = attributes_.find(name);
        if (it == attributes_.end()) {
            throw ZharKeyError("Attribute '" + name + "' not found");
        }
        return it->second;
    }
    
    void set_attribute(const std::string& name, const ZharValue& value) {
        attributes_[name] = value;
    }
    
    void delete_attribute(const std::string& name) {
        attributes_.erase(name);
    }
    
    std::vector<std::string> attribute_names() const {
        std::vector<std::string> names;
        for (const auto& pair : attributes_) {
            names.push_back(pair.first);
        }
        return names;
    }
    
    // String representation
    std::string to_string() const {
        return "<" + class_name_ + " object>";
    }
    
    // Call special method if it exists
    ZharValue call_method(const std::string& method_name, const std::vector<ZharValue>& args);
};

// Function object
class ZharFunction {
private:
    std::string name_;
    std::shared_ptr<Code> code_;
    std::unordered_map<std::string, ZharValue> closure_;
    NativeFunction native_func_;
    bool is_native_;
    
public:
    // Zhar function (from bytecode)
    ZharFunction(const std::string& name, std::shared_ptr<Code> code) 
        : name_(name), code_(code), is_native_(false) {}
    
    // Native function
    ZharFunction(const std::string& name, NativeFunction func)
        : name_(name), native_func_(func), is_native_(true) {}
    
    // Getters
    const std::string& name() const { return name_; }
    bool is_native() const { return is_native_; }
    NativeFunction get_native_func() const { 
        if (!is_native_) {
            throw std::runtime_error("Function is not native");
        }
        return native_func_; 
    }
    
    // For Zhar functions
    std::shared_ptr<Code> code() const { return code_; }
    const std::unordered_map<std::string, ZharValue>& closure() const { return closure_; }
    void set_closure(const std::unordered_map<std::string, ZharValue>& closure) {
        closure_ = closure;
    }
    
    // For native functions
    ZharValue call_native(const std::vector<ZharValue>& args) const {
        if (!is_native_) {
            throw ZharRuntimeError("Function is not native");
        }
        return native_func_(args);
    }
    
    // Call function (dispatches to VM for Zhar functions, direct call for native)
    ZharValue call(ZharVM& vm, const std::vector<ZharValue>& args);
    
    std::string to_string() const {
        return "<function '" + name_ + "'>";
    }
};

// Class object for defining new object types
class ZharClass {
private:
    std::string name_;
    std::unordered_map<std::string, ZharValue> methods_;
    std::unordered_map<std::string, ZharValue> class_attributes_;
    std::shared_ptr<ZharClass> base_class_;
    
public:
    ZharClass(const std::string& name) : name_(name) {}
    
    const std::string& name() const { return name_; }
    
    // Method management
    void add_method(const std::string& name, const ZharValue& method) {
        methods_[name] = method;
    }
    
    bool has_method(const std::string& name) const {
        if (methods_.find(name) != methods_.end()) {
            return true;
        }
        if (base_class_) {
            return base_class_->has_method(name);
        }
        return false;
    }
    
    ZharValue get_method(const std::string& name) const {
        auto it = methods_.find(name);
        if (it != methods_.end()) {
            return it->second;
        }
        if (base_class_) {
            return base_class_->get_method(name);
        }
        throw ZharKeyError("Method '" + name + "' not found");
    }
    
    // Class attributes
    void set_class_attribute(const std::string& name, const ZharValue& value) {
        class_attributes_[name] = value;
    }
    
    bool has_class_attribute(const std::string& name) const {
        return class_attributes_.find(name) != class_attributes_.end();
    }
    
    ZharValue get_class_attribute(const std::string& name) const {
        auto it = class_attributes_.find(name);
        if (it == class_attributes_.end()) {
            throw ZharKeyError("Class attribute '" + name + "' not found");
        }
        return it->second;
    }
    
    // Inheritance
    void set_base_class(std::shared_ptr<ZharClass> base) {
        base_class_ = base;
    }
    
    std::shared_ptr<ZharClass> base_class() const {
        return base_class_;
    }
    
    // Create instance
    std::shared_ptr<ZharObject> create_instance() const {
        return std::make_shared<ZharObject>(name_);
    }
    
    std::string to_string() const {
        return "<class '" + name_ + "'>";
    }
};

// Built-in classes and objects setup
void setup_builtin_classes(std::unordered_map<std::string, ZharValue>& globals);
std::shared_ptr<ZharClass> create_person_class();
std::shared_ptr<ZharClass> create_point_class();

} // namespace zhar

#endif // ZHAR_OBJECT_H