#ifndef ZHAR_DICT_ENHANCED_H
#define ZHAR_DICT_ENHANCED_H

#include "zhar_types.h"
#include <string>
#include <vector>
#include <functional>
#include <mutex>
#include <cassert>

namespace zhar {

// Robin Hood Hash Entry
template<typename K, typename V>
struct RobinHoodEntry {
    K key;
    V value;
    uint32_t hash;          // Cached hash value
    uint32_t distance;      // Distance from ideal position
    bool occupied;
    
    RobinHoodEntry() : hash(0), distance(0), occupied(false) {}
    RobinHoodEntry(const K& k, const V& v, uint32_t h) 
        : key(k), value(v), hash(h), distance(0), occupied(true) {}
};

// Enhanced Dictionary with Robin Hood Hashing
class ZharDictEnhanced {
private:
    using Entry = RobinHoodEntry<std::string, ZharValue>;
    
    std::vector<Entry> buckets_;
    size_t size_;
    size_t capacity_;
    double max_load_factor_;
    
    // Performance tracking
    size_t lookup_count_;
    size_t collision_count_;
    mutable std::mutex stats_mutex_;
    
    // Hash function
    std::hash<std::string> hasher_;
    
    // Robin Hood hashing parameters
    static constexpr size_t MAX_DISTANCE = 64;
    static constexpr double DEFAULT_LOAD_FACTOR = 0.75;
    static constexpr size_t INITIAL_CAPACITY = 16;
    
public:
    // Constructor
    explicit ZharDictEnhanced(size_t initial_capacity = INITIAL_CAPACITY)
        : size_(0), 
          capacity_(initial_capacity),
          max_load_factor_(DEFAULT_LOAD_FACTOR),
          lookup_count_(0),
          collision_count_(0)
    {
        buckets_.resize(capacity_);
    }
    
    // Copy constructor
    ZharDictEnhanced(const ZharDictEnhanced& other) 
        : buckets_(other.buckets_),
          size_(other.size_),
          capacity_(other.capacity_),
          max_load_factor_(other.max_load_factor_),
          lookup_count_(0),
          collision_count_(0) {}
    
    // Assignment operator
    ZharDictEnhanced& operator=(const ZharDictEnhanced& other) {
        if (this != &other) {
            buckets_ = other.buckets_;
            size_ = other.size_;
            capacity_ = other.capacity_;
            max_load_factor_ = other.max_load_factor_;
            lookup_count_ = 0;
            collision_count_ = 0;
        }
        return *this;
    }
    
    // Basic operations
    size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    double load_factor() const { return static_cast<double>(size_) / capacity_; }
    
    // Enhanced insert with Robin Hood hashing
    void insert(const std::string& key, const ZharValue& value) {
        if (load_factor() > max_load_factor_) {
            resize(capacity_ * 2);
        }
        
        uint32_t hash = compute_hash(key);
        size_t index = hash % capacity_;
        uint32_t distance = 0;
        
        Entry new_entry(key, value, hash);
        
        while (true) {
            Entry& current = buckets_[index];
            
            if (!current.occupied) {
                // Empty slot found
                current = new_entry;
                current.distance = distance;
                ++size_;
                return;
            }
            
            if (current.key == key) {
                // Key exists, update value
                current.value = value;
                return;
            }
            
            // Robin Hood: steal from the rich (farther from ideal)
            if (distance > current.distance) {
                std::swap(new_entry, current);
                distance = current.distance;
            }
            
            // Move to next slot
            index = (index + 1) % capacity_;
            ++distance;
            
            {
                std::lock_guard<std::mutex> lock(stats_mutex_);
                ++collision_count_;
            }
            
            // Safety check to prevent infinite loop
            if (distance > capacity_) {
                resize(capacity_ * 2);
                insert(key, value);  // Retry after resize
                return;
            }
        }
    }
    
    // Enhanced lookup
    ZharValue* find(const std::string& key) {
        {
            std::lock_guard<std::mutex> lock(stats_mutex_);
            ++lookup_count_;
        }
        
        uint32_t hash = compute_hash(key);
        size_t index = hash % capacity_;
        uint32_t distance = 0;
        
        while (distance < capacity_) {  // Check entire table if necessary
            const Entry& current = buckets_[index];
            
            if (!current.occupied) {
                return nullptr;  // Key not found
            }
            
            if (current.hash == hash && current.key == key) {
                return const_cast<ZharValue*>(&current.value);
            }
            
            index = (index + 1) % capacity_;
            ++distance;
        }
        
        return nullptr;
    }
    
    // Const version of find
    const ZharValue* find(const std::string& key) const {
        return const_cast<ZharDictEnhanced*>(this)->find(key);
    }
    
    // Operator[] with automatic insertion
    ZharValue& operator[](const std::string& key) {
        ZharValue* found = find(key);
        if (found) {
            return *found;
        }
        
        // Insert default value
        insert(key, ZharValue{});
        return *find(key);  // This should always succeed
    }
    
    // At method with bounds checking
    ZharValue& at(const std::string& key) {
        ZharValue* found = find(key);
        if (!found) {
            throw ZharKeyError("Key not found: " + key);
        }
        return *found;
    }
    
    const ZharValue& at(const std::string& key) const {
        const ZharValue* found = find(key);
        if (!found) {
            throw ZharKeyError("Key not found: " + key);
        }
        return *found;
    }
    
    // Check if key exists
    bool contains(const std::string& key) const {
        return find(key) != nullptr;
    }
    
    // Remove entry
    bool erase(const std::string& key) {
        uint32_t hash = compute_hash(key);
        size_t index = hash % capacity_;
        uint32_t distance = 0;
        
        while (distance <= MAX_DISTANCE) {
            Entry& current = buckets_[index];
            
            if (!current.occupied) {
                return false;  // Key not found
            }
            
            if (current.hash == hash && current.key == key) {
                // Found key, remove it
                current.occupied = false;
                --size_;
                
                // Compact following entries
                compact_after_removal(index);
                return true;
            }
            
            if (current.distance < distance) {
                return false;  // Key not in table
            }
            
            index = (index + 1) % capacity_;
            ++distance;
        }
        
        return false;
    }
    
    // Clear all entries
    void clear() {
        buckets_.assign(capacity_, Entry{});
        size_ = 0;
    }
    
    // Get all keys
    std::vector<std::string> keys() const {
        std::vector<std::string> result;
        result.reserve(size_);
        
        for (const auto& entry : buckets_) {
            if (entry.occupied) {
                result.push_back(entry.key);
            }
        }
        
        return result;
    }
    
    // Get all values
    std::vector<ZharValue> values() const {
        std::vector<ZharValue> result;
        result.reserve(size_);
        
        for (const auto& entry : buckets_) {
            if (entry.occupied) {
                result.push_back(entry.value);
            }
        }
        
        return result;
    }
    
    // Performance statistics
    struct PerformanceStats {
        size_t lookup_count;
        size_t collision_count;
        double avg_distance;
        double load_factor;
        size_t capacity;
    };
    
    PerformanceStats get_performance_stats() const {
        std::lock_guard<std::mutex> lock(stats_mutex_);
        
        double total_distance = 0;
        size_t occupied_slots = 0;
        
        for (const auto& entry : buckets_) {
            if (entry.occupied) {
                total_distance += entry.distance;
                ++occupied_slots;
            }
        }
        
        return {
            lookup_count_,
            collision_count_,
            occupied_slots > 0 ? total_distance / occupied_slots : 0.0,
            load_factor(),
            capacity_
        };
    }
    
private:
    // Compute hash with better distribution
    uint32_t compute_hash(const std::string& key) const {
        uint32_t hash = static_cast<uint32_t>(hasher_(key));
        
        // Improved hash mixing (FNV-1a style)
        hash ^= hash >> 16;
        hash *= 0x85ebca6b;
        hash ^= hash >> 13;
        hash *= 0xc2b2ae35;
        hash ^= hash >> 16;
        
        return hash;
    }
    
    // Resize hash table
    void resize(size_t new_capacity) {
        std::vector<Entry> old_buckets = std::move(buckets_);
        
        capacity_ = new_capacity;
        buckets_.assign(capacity_, Entry{});
        size_t old_size = size_;
        size_ = 0;
        
        // Reinsert all entries
        for (const auto& entry : old_buckets) {
            if (entry.occupied) {
                insert(entry.key, entry.value);
            }
        }
        
        assert(size_ == old_size);
    }
    
    // Compact entries after removal to maintain Robin Hood invariant
    void compact_after_removal(size_t start_index) {
        size_t index = (start_index + 1) % capacity_;
        
        while (buckets_[index].occupied && buckets_[index].distance > 0) {
            Entry& current = buckets_[index];
            size_t prev_index = (index - 1 + capacity_) % capacity_;
            
            // Move entry back one position
            buckets_[prev_index] = current;
            buckets_[prev_index].distance--;
            
            // Clear current position
            current.occupied = false;
            
            index = (index + 1) % capacity_;
        }
    }
};

} // namespace zhar

#endif // ZHAR_DICT_ENHANCED_H