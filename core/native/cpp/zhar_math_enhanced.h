#ifndef ZHAR_MATH_ENHANCED_H
#define ZHAR_MATH_ENHANCED_H

#include "zhar_types.h"
#include "zhar_exception_enhanced.h"
#include <cmath>
#include <vector>
#include <algorithm>
#include <numeric>
#include <random>

namespace zhar {

// Mathematical constants
namespace math_constants {
    constexpr double PI = 3.14159265358979323846;
    constexpr double E = 2.71828182845904523536;
    constexpr double SQRT2 = 1.41421356237309504880;
    constexpr double SQRT3 = 1.73205080756887729352;
    constexpr double GOLDEN_RATIO = 1.61803398874989484820;
    constexpr double EULER_GAMMA = 0.57721566490153286060;
}

// Enhanced Mathematical Functions Library
class ZharMathLibrary {
public:
    
    // === TRIGONOMETRIC FUNCTIONS ===
    
    // Sine function
    static ZharValue sin(const ZharValue& angle) {
        double val = to_double(angle, "синус");
        return ZharValue{std::sin(val)};
    }
    
    // Bulgarian alias: синус
    static ZharValue синус(const ZharValue& angle) {
        return sin(angle);
    }
    
    // Cosine function
    static ZharValue cos(const ZharValue& angle) {
        double val = to_double(angle, "косинус");
        return ZharValue{std::cos(val)};
    }
    
    // Bulgarian alias: косинус
    static ZharValue косинус(const ZharValue& angle) {
        return cos(angle);
    }
    
    // Tangent function
    static ZharValue tan(const ZharValue& angle) {
        double val = to_double(angle, "тангенс");
        return ZharValue{std::tan(val)};
    }
    
    // Bulgarian alias: тангенс
    static ZharValue тангенс(const ZharValue& angle) {
        return tan(angle);
    }
    
    // Arcsine function
    static ZharValue asin(const ZharValue& value) {
        double val = to_double(value, "арксинус");
        if (val < -1.0 || val > 1.0) {
            ZHAR_THROW_RUNTIME("asin domain error", "Стойността за арксинус трябва да е между -1 и 1");
        }
        return ZharValue{std::asin(val)};
    }
    
    // Bulgarian alias: арксинус
    static ZharValue арксинус(const ZharValue& value) {
        return asin(value);
    }
    
    // Arccosine function
    static ZharValue acos(const ZharValue& value) {
        double val = to_double(value, "арккосинус");
        if (val < -1.0 || val > 1.0) {
            ZHAR_THROW_RUNTIME("acos domain error", "Стойността за арккосинус трябва да е между -1 и 1");
        }
        return ZharValue{std::acos(val)};
    }
    
    // Bulgarian alias: арккосинус
    static ZharValue арккосинус(const ZharValue& value) {
        return acos(value);
    }
    
    // Arctangent function
    static ZharValue atan(const ZharValue& value) {
        double val = to_double(value, "арктангенс");
        return ZharValue{std::atan(val)};
    }
    
    // Bulgarian alias: арктангенс
    static ZharValue арктангенс(const ZharValue& value) {
        return atan(value);
    }
    
    // Arctangent2 function
    static ZharValue atan2(const ZharValue& y, const ZharValue& x) {
        double y_val = to_double(y, "арктангенс2");
        double x_val = to_double(x, "арктангенс2");
        return ZharValue{std::atan2(y_val, x_val)};
    }
    
    // Bulgarian alias: арктангенс2
    static ZharValue арктангенс2(const ZharValue& y, const ZharValue& x) {
        return atan2(y, x);
    }
    
    // === LOGARITHMIC FUNCTIONS ===
    
    // Natural logarithm
    static ZharValue log(const ZharValue& value) {
        double val = to_double(value, "логаритъм");
        if (val <= 0.0) {
            ZHAR_THROW_RUNTIME("log domain error", "Логаритъмът може да се изчисли само за положителни числа");
        }
        return ZharValue{std::log(val)};
    }
    
    // Bulgarian alias: логаритъм
    static ZharValue логаритъм(const ZharValue& value) {
        return log(value);
    }
    
    // Base 10 logarithm
    static ZharValue log10(const ZharValue& value) {
        double val = to_double(value, "десетичен_логаритъм");
        if (val <= 0.0) {
            ZHAR_THROW_RUNTIME("log10 domain error", "Десетичният логаритъм може да се изчисли само за положителни числа");
        }
        return ZharValue{std::log10(val)};
    }
    
    // Bulgarian alias: десетичен_логаритъм
    static ZharValue десетичен_логаритъм(const ZharValue& value) {
        return log10(value);
    }
    
    // Base 2 logarithm
    static ZharValue log2(const ZharValue& value) {
        double val = to_double(value, "двоичен_логаритъм");
        if (val <= 0.0) {
            ZHAR_THROW_RUNTIME("log2 domain error", "Двоичният логаритъм може да се изчисли само за положителни числа");
        }
        return ZharValue{std::log2(val)};
    }
    
    // Bulgarian alias: двоичен_логаритъм
    static ZharValue двоичен_логаритъм(const ZharValue& value) {
        return log2(value);
    }
    
    // === EXPONENTIAL FUNCTIONS ===
    
    // Natural exponential
    static ZharValue exp(const ZharValue& value) {
        double val = to_double(value, "експонента");
        return ZharValue{std::exp(val)};
    }
    
    // Bulgarian alias: експонента
    static ZharValue експонента(const ZharValue& value) {
        return exp(value);
    }
    
    // Power function
    static ZharValue pow(const ZharValue& base, const ZharValue& exponent) {
        double base_val = to_double(base, "степенуване");
        double exp_val = to_double(exponent, "степенуване");
        return ZharValue{std::pow(base_val, exp_val)};
    }
    
    // Bulgarian alias: степенуване
    static ZharValue степенуване(const ZharValue& base, const ZharValue& exponent) {
        return pow(base, exponent);
    }
    
    // Square root
    static ZharValue sqrt(const ZharValue& value) {
        double val = to_double(value, "корен");
        if (val < 0.0) {
            ZHAR_THROW_RUNTIME("sqrt domain error", "Квадратният корен може да се изчисли само за неотрицателни числа");
        }
        return ZharValue{std::sqrt(val)};
    }
    
    // Bulgarian alias: корен
    static ZharValue корен(const ZharValue& value) {
        return sqrt(value);
    }
    
    // === STATISTICAL FUNCTIONS ===
    
    // Average/Mean
    static ZharValue mean(const std::vector<ZharValue>& values) {
        if (values.empty()) {
            ZHAR_THROW_RUNTIME("Empty dataset for mean", "Не може да се изчисли средно аритметично на празен набор от данни");
        }
        
        double sum = 0.0;
        for (const auto& val : values) {
            sum += to_double(val, "средно_аритметично");
        }
        
        return ZharValue{sum / static_cast<double>(values.size())};
    }
    
    // Bulgarian alias: средно_аритметично
    static ZharValue средно_аритметично(const std::vector<ZharValue>& values) {
        return mean(values);
    }
    
    // Median
    static ZharValue median(const std::vector<ZharValue>& values) {
        if (values.empty()) {
            ZHAR_THROW_RUNTIME("Empty dataset for median", "Не може да се изчисли медиана на празен набор от данни");
        }
        
        std::vector<double> nums;
        nums.reserve(values.size());
        
        for (const auto& val : values) {
            nums.push_back(to_double(val, "медиана"));
        }
        
        std::sort(nums.begin(), nums.end());
        
        size_t n = nums.size();
        if (n % 2 == 0) {
            return ZharValue{(nums[n/2 - 1] + nums[n/2]) / 2.0};
        } else {
            return ZharValue{nums[n/2]};
        }
    }
    
    // Bulgarian alias: медиана
    static ZharValue медиана(const std::vector<ZharValue>& values) {
        return median(values);
    }
    
    // Standard deviation
    static ZharValue stddev(const std::vector<ZharValue>& values) {
        if (values.size() < 2) {
            ZHAR_THROW_RUNTIME("Insufficient data for stddev", "Нужни са поне 2 стойности за изчисляване на стандартно отклонение");
        }
        
        double mean_val = std::get<double>(mean(values));
        double sum_sq_diff = 0.0;
        
        for (const auto& val : values) {
            double num = to_double(val, "стандартно_отклонение");
            double diff = num - mean_val;
            sum_sq_diff += diff * diff;
        }
        
        double variance = sum_sq_diff / (static_cast<double>(values.size()) - 1.0);
        return ZharValue{std::sqrt(variance)};
    }
    
    // Bulgarian alias: стандартно_отклонение
    static ZharValue стандартно_отклонение(const std::vector<ZharValue>& values) {
        return stddev(values);
    }
    
    // Variance
    static ZharValue variance(const std::vector<ZharValue>& values) {
        if (values.size() < 2) {
            ZHAR_THROW_RUNTIME("Insufficient data for variance", "Нужни са поне 2 стойности за изчисляване на дисперсия");
        }
        
        double mean_val = std::get<double>(mean(values));
        double sum_sq_diff = 0.0;
        
        for (const auto& val : values) {
            double num = to_double(val, "дисперсия");
            double diff = num - mean_val;
            sum_sq_diff += diff * diff;
        }
        
        return ZharValue{sum_sq_diff / (static_cast<double>(values.size()) - 1.0)};
    }
    
    // Bulgarian alias: дисперсия
    static ZharValue дисперсия(const std::vector<ZharValue>& values) {
        return variance(values);
    }
    
    // === UTILITY FUNCTIONS ===
    
    // Absolute value
    static ZharValue abs(const ZharValue& value) {
        if (std::holds_alternative<long>(value)) {
            return ZharValue{std::abs(std::get<long>(value))};
        } else if (std::holds_alternative<double>(value)) {
            return ZharValue{std::abs(std::get<double>(value))};
        } else {
            ZHAR_THROW_TYPE("Invalid type for abs", "Невалиден тип за абсолютна стойност");
            return ZharValue{}; // Unreachable, but suppresses warning
        }
    }
    
    // Bulgarian alias: абсолютна_стойност
    static ZharValue абсолютна_стойност(const ZharValue& value) {
        return abs(value);
    }
    
    // Floor function
    static ZharValue floor(const ZharValue& value) {
        double val = to_double(value, "под");
        return ZharValue{std::floor(val)};
    }
    
    // Bulgarian alias: под
    static ZharValue под(const ZharValue& value) {
        return floor(value);
    }
    
    // Ceiling function
    static ZharValue ceil(const ZharValue& value) {
        double val = to_double(value, "таван");
        return ZharValue{std::ceil(val)};
    }
    
    // Bulgarian alias: таван
    static ZharValue таван(const ZharValue& value) {
        return ceil(value);
    }
    
    // Round function
    static ZharValue round(const ZharValue& value) {
        double val = to_double(value, "закръгляване");
        return ZharValue{std::round(val)};
    }
    
    // Bulgarian alias: закръгляване
    static ZharValue закръгляване(const ZharValue& value) {
        return round(value);
    }
    
    // Maximum of two values
    static ZharValue max(const ZharValue& a, const ZharValue& b) {
        double a_val = to_double(a, "максимум");
        double b_val = to_double(b, "максимум");
        return ZharValue{std::max(a_val, b_val)};
    }
    
    // Bulgarian alias: максимум
    static ZharValue максимум(const ZharValue& a, const ZharValue& b) {
        return max(a, b);
    }
    
    // Minimum of two values
    static ZharValue min(const ZharValue& a, const ZharValue& b) {
        double a_val = to_double(a, "минимум");
        double b_val = to_double(b, "минимум");
        return ZharValue{std::min(a_val, b_val)};
    }
    
    // Bulgarian alias: минимум
    static ZharValue минимум(const ZharValue& a, const ZharValue& b) {
        return min(a, b);
    }
    
    // === RANDOM FUNCTIONS ===
    
    // Random number between 0 and 1
    static ZharValue random() {
        static std::random_device rd;
        static std::mt19937 gen(rd());
        static std::uniform_real_distribution<double> dis(0.0, 1.0);
        
        return ZharValue{dis(gen)};
    }
    
    // Bulgarian alias: произволно
    static ZharValue произволно() {
        return random();
    }
    
    // Random integer between min and max (inclusive)
    static ZharValue random_int(const ZharValue& min_val, const ZharValue& max_val) {
        long min_num = to_long(min_val, "произволно_число");
        long max_num = to_long(max_val, "произволно_число");
        
        if (min_num > max_num) {
            ZHAR_THROW_RUNTIME("Invalid range for random_int", "Невалиден диапазон за произволно число");
        }
        
        static std::random_device rd;
        static std::mt19937 gen(rd());
        std::uniform_int_distribution<long> dis(min_num, max_num);
        
        return ZharValue{dis(gen)};
    }
    
    // Bulgarian alias: произволно_число
    static ZharValue произволно_число(const ZharValue& min_val, const ZharValue& max_val) {
        return random_int(min_val, max_val);
    }
    
    // === MATHEMATICAL CONSTANTS ===
    
    static ZharValue pi() { return ZharValue{math_constants::PI}; }
    static ZharValue пи() { return pi(); }
    
    static ZharValue e() { return ZharValue{math_constants::E}; }
    static ZharValue е() { return e(); }
    
    static ZharValue euler_gamma() { return ZharValue{math_constants::EULER_GAMMA}; }
    static ZharValue ойлерова_константа() { return euler_gamma(); }
    
private:
    // Helper function to convert ZharValue to double
    static double to_double(const ZharValue& value, const std::string& function_name) {
        if (std::holds_alternative<long>(value)) {
            return static_cast<double>(std::get<long>(value));
        } else if (std::holds_alternative<double>(value)) {
            return std::get<double>(value);
        } else {
            ZHAR_THROW_TYPE("Invalid type for " + function_name, 
                           "Невалиден тип за " + function_name);
            return 0.0; // Unreachable, but suppresses warning
        }
    }
    
    // Helper function to convert ZharValue to long
    static long to_long(const ZharValue& value, const std::string& function_name) {
        if (std::holds_alternative<long>(value)) {
            return std::get<long>(value);
        } else if (std::holds_alternative<double>(value)) {
            double d = std::get<double>(value);
            return static_cast<long>(std::round(d));
        } else {
            ZHAR_THROW_TYPE("Invalid type for " + function_name, 
                           "Невалиден тип за " + function_name);
            return 0; // Unreachable, but suppresses warning
        }
    }
};

} // namespace zhar

#endif // ZHAR_MATH_ENHANCED_H