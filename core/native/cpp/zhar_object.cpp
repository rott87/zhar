#include "zhar_object.h"
#include "zhar_vm.h"
#include <iostream>
#include <cmath>

namespace zhar {

// ZharObject implementation
ZharValue ZharObject::call_method(const std::string& method_name, const std::vector<ZharValue>& args) {
    // Check if the method exists as an attribute
    if (has_attribute(method_name)) {
        ZharValue method = get_attribute(method_name);
        
        // If it's a function, call it with self as first argument
        if (std::holds_alternative<std::shared_ptr<ZharFunction>>(method)) {
            auto func = std::get<std::shared_ptr<ZharFunction>>(method);
            if (func->is_native()) {
                // For native methods, pass self as first argument
                std::vector<ZharValue> method_args;
                method_args.push_back(std::make_shared<ZharObject>(*this));
                method_args.insert(method_args.end(), args.begin(), args.end());
                return func->call_native(method_args);
            } else {
                // For user-defined methods, would need VM context
                throw ZharRuntimeError("User-defined methods not yet implemented");
            }
        }
        
        // If it's not a callable, just return the attribute
        return method;
    }
    
    throw ZharKeyError("Method '" + method_name + "' not found in " + class_name_);
}

// ZharFunction implementation  
ZharValue ZharFunction::call(ZharVM& vm, const std::vector<ZharValue>& args) {
    if (is_native_) {
        return native_func_(args);
    } else {
        // For user-defined functions, create new frame and execute
        // This is a placeholder - full implementation would handle parameter binding, etc.
        throw ZharRuntimeError("User-defined function calls not yet implemented");
    }
}

// Built-in class creation functions
std::shared_ptr<ZharClass> create_person_class() {
    auto person_class = std::make_shared<ZharClass>("Човек");
    
    // Constructor-like method
    person_class->add_method("нов", create_native_function("нов", 
        [](const std::vector<ZharValue>& args) -> ZharValue {
            if (args.size() != 2) {
                throw ZharRuntimeError("Човек constructor requires 2 arguments: име, години");
            }
            
            if (!std::holds_alternative<ZharString>(args[0])) {
                throw ZharTypeError("First argument (име) must be string");
            }
            
            if (!std::holds_alternative<ZharInt>(args[1])) {
                throw ZharTypeError("Second argument (години) must be integer");
            }
            
            auto person = std::make_shared<ZharObject>("Човек");
            person->set_attribute("име", args[0]);
            person->set_attribute("години", args[1]);
            
            return person;
        }));
    
    // Instance methods
    person_class->add_method("представи_се", create_native_function("представи_се", 
        [](const std::vector<ZharValue>& args) -> ZharValue {
            if (args.empty() || !std::holds_alternative<std::shared_ptr<ZharObject>>(args[0])) {
                throw ZharRuntimeError("представи_се requires self as first argument");
            }
            
            auto self = std::get<std::shared_ptr<ZharObject>>(args[0]);
            
            if (!self->has_attribute("име") || !self->has_attribute("години")) {
                throw ZharRuntimeError("Person object missing required attributes");
            }
            
            auto име = self->get_attribute("име");
            auto години = self->get_attribute("години");
            
            std::string presentation = "Здравейте, аз съм " + to_string(име) + 
                                     " и съм на " + to_string(години) + " години.";
            std::cout << presentation << std::endl;
            
            return nullptr;
        }));
    
    person_class->add_method("стартирай_рожден_ден", create_native_function("стартирай_рожден_ден",
        [](const std::vector<ZharValue>& args) -> ZharValue {
            if (args.empty() || !std::holds_alternative<std::shared_ptr<ZharObject>>(args[0])) {
                throw ZharRuntimeError("стартирай_рожден_ден requires self as first argument");
            }
            
            auto self = std::get<std::shared_ptr<ZharObject>>(args[0]);
            
            if (!self->has_attribute("години")) {
                throw ZharRuntimeError("Person object missing години attribute");
            }
            
            auto години = self->get_attribute("години");
            if (!std::holds_alternative<ZharInt>(години)) {
                throw ZharTypeError("години must be integer");
            }
            
            ZharInt new_age = std::get<ZharInt>(години) + 1;
            self->set_attribute("години", new_age);
            
            std::cout << "Честит рожден ден! Сега сте на " << new_age << " години." << std::endl;
            
            return nullptr;
        }));
    
    return person_class;
}

std::shared_ptr<ZharClass> create_point_class() {
    auto point_class = std::make_shared<ZharClass>("Точка");
    
    // Constructor
    point_class->add_method("нов", create_native_function("нов",
        [](const std::vector<ZharValue>& args) -> ZharValue {
            if (args.size() != 2) {
                throw ZharRuntimeError("Точка constructor requires 2 arguments: x, y");
            }
            
            // Accept both int and float for coordinates
            if (!std::holds_alternative<ZharInt>(args[0]) && 
                !std::holds_alternative<ZharFloat>(args[0])) {
                throw ZharTypeError("First argument (x) must be numeric");
            }
            
            if (!std::holds_alternative<ZharInt>(args[1]) && 
                !std::holds_alternative<ZharFloat>(args[1])) {
                throw ZharTypeError("Second argument (y) must be numeric");
            }
            
            auto point = std::make_shared<ZharObject>("Точка");
            point->set_attribute("x", args[0]);
            point->set_attribute("y", args[1]);
            
            return point;
        }));
    
    // Distance method
    point_class->add_method("разстояние_до", create_native_function("разстояние_до",
        [](const std::vector<ZharValue>& args) -> ZharValue {
            if (args.size() != 2) {
                throw ZharRuntimeError("разстояние_до requires self and other point");
            }
            
            if (!std::holds_alternative<std::shared_ptr<ZharObject>>(args[0]) ||
                !std::holds_alternative<std::shared_ptr<ZharObject>>(args[1])) {
                throw ZharTypeError("Both arguments must be Point objects");
            }
            
            auto self = std::get<std::shared_ptr<ZharObject>>(args[0]);
            auto other = std::get<std::shared_ptr<ZharObject>>(args[1]);
            
            if (self->class_name() != "Точка" || other->class_name() != "Точка") {
                throw ZharTypeError("Both arguments must be Point objects");
            }
            
            // Get coordinates
            auto x1_val = self->get_attribute("x");
            auto y1_val = self->get_attribute("y");
            auto x2_val = other->get_attribute("x");
            auto y2_val = other->get_attribute("y");
            
            // Convert to double
            double x1 = std::holds_alternative<ZharInt>(x1_val) ? 
                static_cast<double>(std::get<ZharInt>(x1_val)) : std::get<ZharFloat>(x1_val);
            double y1 = std::holds_alternative<ZharInt>(y1_val) ? 
                static_cast<double>(std::get<ZharInt>(y1_val)) : std::get<ZharFloat>(y1_val);
            double x2 = std::holds_alternative<ZharInt>(x2_val) ? 
                static_cast<double>(std::get<ZharInt>(x2_val)) : std::get<ZharFloat>(x2_val);
            double y2 = std::holds_alternative<ZharInt>(y2_val) ? 
                static_cast<double>(std::get<ZharInt>(y2_val)) : std::get<ZharFloat>(y2_val);
            
            // Calculate distance
            double dx = x2 - x1;
            double dy = y2 - y1;
            double distance = std::sqrt(dx * dx + dy * dy);
            
            return distance;
        }));
    
    // String representation method
    point_class->add_method("като_текст", create_native_function("като_текст",
        [](const std::vector<ZharValue>& args) -> ZharValue {
            if (args.empty() || !std::holds_alternative<std::shared_ptr<ZharObject>>(args[0])) {
                throw ZharRuntimeError("като_текст requires self as first argument");
            }
            
            auto self = std::get<std::shared_ptr<ZharObject>>(args[0]);
            
            auto x = self->get_attribute("x");
            auto y = self->get_attribute("y");
            
            std::string result = "Точка(" + to_string(x) + ", " + to_string(y) + ")";
            return result;
        }));
    
    return point_class;
}

void setup_builtin_classes(std::unordered_map<std::string, ZharValue>& globals) {
    // Add built-in classes to globals
    auto person_class = create_person_class();
    auto point_class = create_point_class();
    
    globals["Човек"] = person_class;
    globals["Точка"] = point_class;
    
    // Helper constructor functions
    globals["НовЧовек"] = create_native_function("НовЧовек",
        [person_class](const std::vector<ZharValue>& args) -> ZharValue {
            auto constructor = person_class->get_method("нов");
            auto func = std::get<std::shared_ptr<ZharFunction>>(constructor);
            return func->call_native(args);
        });
    
    globals["НоваТочка"] = create_native_function("НоваТочка", 
        [point_class](const std::vector<ZharValue>& args) -> ZharValue {
            auto constructor = point_class->get_method("нов");
            auto func = std::get<std::shared_ptr<ZharFunction>>(constructor);
            return func->call_native(args);
        });
    
    // Object utility functions
    globals["ИмаАтрибут"] = create_native_function("ИмаАтрибут",
        [](const std::vector<ZharValue>& args) -> ZharValue {
            if (args.size() != 2) {
                throw ZharRuntimeError("ИмаАтрибут requires 2 arguments: object, attribute_name");
            }
            
            if (!std::holds_alternative<std::shared_ptr<ZharObject>>(args[0])) {
                throw ZharTypeError("First argument must be an object");
            }
            
            if (!std::holds_alternative<ZharString>(args[1])) {
                throw ZharTypeError("Second argument must be a string");
            }
            
            auto obj = std::get<std::shared_ptr<ZharObject>>(args[0]);
            auto attr_name = std::get<ZharString>(args[1]);
            
            return obj->has_attribute(attr_name);
        });
    
    globals["ВземиАтрибут"] = create_native_function("ВземиАтрибут",
        [](const std::vector<ZharValue>& args) -> ZharValue {
            if (args.size() < 2 || args.size() > 3) {
                throw ZharRuntimeError("ВземиАтрибут requires 2-3 arguments: object, attribute_name, [default]");
            }
            
            if (!std::holds_alternative<std::shared_ptr<ZharObject>>(args[0])) {
                throw ZharTypeError("First argument must be an object");
            }
            
            if (!std::holds_alternative<ZharString>(args[1])) {
                throw ZharTypeError("Second argument must be a string");
            }
            
            auto obj = std::get<std::shared_ptr<ZharObject>>(args[0]);
            auto attr_name = std::get<ZharString>(args[1]);
            
            if (obj->has_attribute(attr_name)) {
                return obj->get_attribute(attr_name);
            } else if (args.size() == 3) {
                return args[2]; // return default value
            } else {
                throw ZharKeyError("Attribute '" + attr_name + "' not found");
            }
        });
    
    globals["ЗадайАтрибут"] = create_native_function("ЗадайАтрибут",
        [](const std::vector<ZharValue>& args) -> ZharValue {
            if (args.size() != 3) {
                throw ZharRuntimeError("ЗадайАтрибут requires 3 arguments: object, attribute_name, value");
            }
            
            if (!std::holds_alternative<std::shared_ptr<ZharObject>>(args[0])) {
                throw ZharTypeError("First argument must be an object");
            }
            
            if (!std::holds_alternative<ZharString>(args[1])) {
                throw ZharTypeError("Second argument must be a string");
            }
            
            auto obj = std::get<std::shared_ptr<ZharObject>>(args[0]);
            auto attr_name = std::get<ZharString>(args[1]);
            auto value = args[2];
            
            obj->set_attribute(attr_name, value);
            
            return nullptr;
        });
    
    globals["СписъкАтрибути"] = create_native_function("СписъкАтрибути",
        [](const std::vector<ZharValue>& args) -> ZharValue {
            if (args.size() != 1) {
                throw ZharRuntimeError("СписъкАтрибути requires 1 argument: object");
            }
            
            if (!std::holds_alternative<std::shared_ptr<ZharObject>>(args[0])) {
                throw ZharTypeError("Argument must be an object");
            }
            
            auto obj = std::get<std::shared_ptr<ZharObject>>(args[0]);
            auto attr_names = obj->attribute_names();
            
            std::vector<ZharValue> result;
            for (const auto& name : attr_names) {
                result.push_back(name);
            }
            
            return create_zhar_list(result);
        });
}

} // namespace zhar