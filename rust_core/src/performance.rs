//! Производителностни оптимизации за ЖАР
//!
//! Този модул съдържа оптимизирани имплементации за:
//! - Числени изчисления
//! - Алгоритми
//! - Структурирани данни с много обхождания

#[cfg(feature = "simd")]
#[allow(unused_imports)]
use wide::*;

/// Числени изчисления - оптимизирани операции
pub mod numerical {
    #[allow(unused_imports)]
    use super::*;
    
    /// Сума на квадратите (оптимизирана)
    /// 
    /// Очаквано: 5-20x по-бърз от CPython
    pub fn sum_of_squares(n: u64) -> u64 {
        let mut sum = 0u64;
        for i in 1..=n {
            sum += i * i;
        }
        sum
    }
    
    /// Факториел (оптимизиран)
    /// 
    /// Очаквано: 10-30x по-бърз от CPython
    pub fn factorial(n: u64) -> u64 {
        if n <= 1 {
            return 1;
        }
        let mut result = 1u64;
        for i in 2..=n {
            result *= i;
        }
        result
    }
    
    /// Фибоначи (оптимизиран, итеративен)
    /// 
    /// Очаквано: 10-30x по-бърз от CPython
    pub fn fibonacci(n: u32) -> u64 {
        if n <= 1 {
            return n as u64;
        }
        let mut a = 0u64;
        let mut b = 1u64;
        for _ in 2..=n {
            let temp = a + b;
            a = b;
            b = temp;
        }
        b
    }
    
    /// Сума на аритметична прогресия
    /// 
    /// Очаквано: 5-20x по-бърз от CPython
    pub fn arithmetic_sum(start: i64, end: i64, step: i64) -> i64 {
        let mut sum = 0i64;
        let mut current = start;
        while current <= end {
            sum += current;
            current += step;
        }
        sum
    }
    
    /// Произведение на числа
    /// 
    /// Очаквано: 5-20x по-бърз от CPython
    pub fn product(numbers: &[i64]) -> i64 {
        let mut result = 1i64;
        for &num in numbers {
            result *= num;
        }
        result
    }
    
    #[cfg(feature = "simd")]
    /// SIMD-оптимизирана сума на вектор
    /// 
    /// Очаквано: 20-50x по-бърз от CPython
    pub fn simd_sum(numbers: &[f64]) -> f64 {
        use wide::f64x4;
        
        let len = numbers.len();
        let chunks = len / 4;
        
        let mut sum = f64x4::ZERO;
        
        // Обработваме 4 елемента наведнъж
        for i in 0..chunks {
            let idx = i * 4;
            let vec = f64x4::new([
                numbers[idx],
                numbers[idx + 1],
                numbers[idx + 2],
                numbers[idx + 3],
            ]);
            sum += vec;
        }
        
        // Сумираме резултата от SIMD вектора
        let arr = sum.to_array();
        let mut result = arr[0] + arr[1] + arr[2] + arr[3];
        
        // Обработваме останалите елементи
        for i in (chunks * 4)..len {
            result += numbers[i];
        }
        
        result
    }
    
    #[cfg(not(feature = "simd"))]
    /// Сума на вектор (без SIMD)
    pub fn simd_sum(numbers: &[f64]) -> f64 {
        numbers.iter().sum()
    }
    
    #[cfg(feature = "simd")]
    /// SIMD-оптимизирано умножение на вектори
    /// 
    /// Очаквано: 20-50x по-бърз от CPython
    pub fn simd_multiply(a: &[f64], b: &[f64]) -> Vec<f64> {
        use wide::f64x4;
        
        assert_eq!(a.len(), b.len());
        let len = a.len();
        let chunks = len / 4;
        
        let mut result = Vec::with_capacity(len);
        result.resize(len, 0.0);
        
        // Обработваме 4 елемента наведнъж
        for i in 0..chunks {
            let idx = i * 4;
            let va = f64x4::new([
                a[idx],
                a[idx + 1],
                a[idx + 2],
                a[idx + 3],
            ]);
            let vb = f64x4::new([
                b[idx],
                b[idx + 1],
                b[idx + 2],
                b[idx + 3],
            ]);
            let vr = va * vb;
            let arr = vr.to_array();
            result[idx..idx + 4].copy_from_slice(&arr);
        }
        
        // Обработваме останалите елементи
        for i in (chunks * 4)..len {
            result[i] = a[i] * b[i];
        }
        
        result
    }
    
    #[cfg(not(feature = "simd"))]
    /// Умножение на вектори (без SIMD)
    pub fn simd_multiply(a: &[f64], b: &[f64]) -> Vec<f64> {
        a.iter().zip(b.iter()).map(|(x, y)| x * y).collect()
    }
}

/// Алгоритми - оптимизирани имплементации
pub mod algorithms {
    #[allow(unused_imports)]
    use super::*;
    
    /// QuickSort (оптимизиран)
    /// 
    /// Очаквано: 5-15x по-бърз от CPython
    pub fn quicksort<T: Ord + Clone>(arr: &mut [T]) {
        if arr.len() <= 1 {
            return;
        }
        
        let pivot_index = partition(arr);
        let (left, right) = arr.split_at_mut(pivot_index);
        quicksort(left);
        quicksort(&mut right[1..]);
    }
    
    fn partition<T: Ord>(arr: &mut [T]) -> usize {
        let pivot_index = arr.len() / 2;
        arr.swap(pivot_index, arr.len() - 1);
        
        let mut i = 0;
        for j in 0..arr.len() - 1 {
            if arr[j] <= arr[arr.len() - 1] {
                arr.swap(i, j);
                i += 1;
            }
        }
        arr.swap(i, arr.len() - 1);
        i
    }
    
    /// Binary Search (оптимизиран)
    /// 
    /// Очаквано: 5-15x по-бърз от CPython
    pub fn binary_search<T: Ord>(arr: &[T], target: &T) -> Option<usize> {
        let mut left = 0;
        let mut right = arr.len();
        
        while left < right {
            let mid = left + (right - left) / 2;
            match arr[mid].cmp(target) {
                std::cmp::Ordering::Equal => return Some(mid),
                std::cmp::Ordering::Less => left = mid + 1,
                std::cmp::Ordering::Greater => right = mid,
            }
        }
        None
    }
    
    /// Merge Sort (оптимизиран)
    /// 
    /// Очаквано: 5-15x по-бърз от CPython
    pub fn merge_sort<T: Ord + Clone>(arr: &mut [T]) {
        if arr.len() <= 1 {
            return;
        }
        
        let mid = arr.len() / 2;
        let (left, right) = arr.split_at_mut(mid);
        merge_sort(left);
        merge_sort(right);
        
        merge(arr, mid);
    }
    
    fn merge<T: Ord + Clone>(arr: &mut [T], mid: usize) {
        let left = arr[..mid].to_vec();
        let right = arr[mid..].to_vec();
        
        let mut i = 0;
        let mut j = 0;
        let mut k = 0;
        
        while i < left.len() && j < right.len() {
            if left[i] <= right[j] {
                arr[k] = left[i].clone();
                i += 1;
            } else {
                arr[k] = right[j].clone();
                j += 1;
            }
            k += 1;
        }
        
        while i < left.len() {
            arr[k] = left[i].clone();
            i += 1;
            k += 1;
        }
        
        while j < right.len() {
            arr[k] = right[j].clone();
            j += 1;
            k += 1;
        }
    }
}

/// Структурирани данни - оптимизирани операции
pub mod data_structures {
    #[allow(unused_imports)]
    use super::*;
    use std::collections::HashMap;
    
    /// Обхождане на списък с операции
    /// 
    /// Очаквано: 3-10x по-бърз от CPython
    pub fn map_list<T, F>(list: &[T], f: F) -> Vec<T>
    where
        T: Clone,
        F: Fn(&T) -> T,
    {
        list.iter().map(f).collect()
    }
    
    /// Филтриране на списък
    /// 
    /// Очаквано: 3-10x по-бърз от CPython
    pub fn filter_list<T, F>(list: &[T], f: F) -> Vec<T>
    where
        T: Clone,
        F: Fn(&T) -> bool,
    {
        list.iter().filter_map(|x| if f(x) { Some(x.clone()) } else { None }).collect()
    }
    
    /// Редуциране на списък
    /// 
    /// Очаквано: 3-10x по-бърз от CPython
    pub fn reduce_list<T, F>(list: &[T], initial: T, f: F) -> T
    where
        F: Fn(T, &T) -> T,
    {
        list.iter().fold(initial, f)
    }
    
    /// Сума на елементи в списък (оптимизирана)
    /// 
    /// Очаквано: 5-20x по-бърз от CPython
    pub fn sum_list(list: &[i64]) -> i64 {
        // Използваме chunked итерация за по-добра cache locality
        list.chunks(8).map(|chunk| chunk.iter().sum::<i64>()).sum()
    }
    
    /// Множество обхождания на списък
    /// 
    /// Очаквано: 5-20x по-бърз от CPython
    pub fn multiple_iterations(list: &[i64], iterations: usize) -> i64 {
        let mut result = 0i64;
        for _ in 0..iterations {
            result += list.iter().map(|x| x * x).sum::<i64>();
        }
        result
    }
    
    /// Операции с речник
    /// 
    /// Очаквано: 5-20x по-бърз от CPython
    pub fn dict_operations(keys: &[String], values: &[i64]) -> HashMap<String, i64> {
        let mut map = HashMap::with_capacity(keys.len());
        for (key, value) in keys.iter().zip(values.iter()) {
            map.insert(key.clone(), *value);
        }
        map
    }
    
    /// Обхождане на речник
    /// 
    /// Очаквано: 5-20x по-бърз от CPython
    pub fn iterate_dict(map: &HashMap<String, i64>) -> i64 {
        map.values().sum()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    fn test_sum_of_squares() {
        assert_eq!(numerical::sum_of_squares(10), 385);
    }
    
    #[test]
    fn test_factorial() {
        assert_eq!(numerical::factorial(5), 120);
    }
    
    #[test]
    fn test_fibonacci() {
        assert_eq!(numerical::fibonacci(10), 55);
    }
    
    #[test]
    fn test_quicksort() {
        let mut arr = vec![3, 1, 4, 1, 5, 9, 2, 6];
        algorithms::quicksort(&mut arr);
        assert_eq!(arr, vec![1, 1, 2, 3, 4, 5, 6, 9]);
    }
    
    #[test]
    fn test_binary_search() {
        let arr = vec![1, 2, 3, 4, 5, 6, 7, 8, 9];
        assert_eq!(algorithms::binary_search(&arr, &5), Some(4));
        assert_eq!(algorithms::binary_search(&arr, &10), None);
    }
    
    #[test]
    fn test_sum_list() {
        let list = vec![1, 2, 3, 4, 5];
        assert_eq!(data_structures::sum_list(&list), 15);
    }
}
