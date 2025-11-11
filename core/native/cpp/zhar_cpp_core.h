/**
 * ЖАР C++ Core v2 - C ABI Interface
 * 
 * Safe FFI API for vector operations (i64/f64)
 * All functions use C linkage for compatibility
 */

#ifndef ZHAR_CPP_CORE_H
#define ZHAR_CPP_CORE_H

#ifdef __cplusplus
extern "C" {
#endif

#include <stdint.h>
#include <stddef.h>

/**
 * Get library version string
 * Returns: "2.0.0" or similar
 */
const char* zhar_version(void);

/**
 * Vector sum for int64_t
 * 
 * @param data Pointer to int64_t array
 * @param len Length of array
 * @return Sum of all elements
 */
int64_t zhar_vector_sum_i64(const int64_t* data, size_t len);

/**
 * Vector sum for double
 * 
 * @param data Pointer to double array
 * @param len Length of array
 * @return Sum of all elements
 */
double zhar_vector_sum_f64(const double* data, size_t len);

/**
 * Vector dot product for int64_t
 * 
 * @param a Pointer to first int64_t array
 * @param b Pointer to second int64_t array
 * @param len Length of arrays (must be equal)
 * @return Dot product (sum of a[i] * b[i])
 */
int64_t zhar_vector_dot_i64(const int64_t* a, const int64_t* b, size_t len);

/**
 * Vector dot product for double
 * 
 * @param a Pointer to first double array
 * @param b Pointer to second double array
 * @param len Length of arrays (must be equal)
 * @return Dot product (sum of a[i] * b[i])
 */
double zhar_vector_dot_f64(const double* a, const double* b, size_t len);

/**
 * Vector addition for int64_t (in-place: result stored in a)
 * 
 * @param a Pointer to first int64_t array (modified in-place)
 * @param b Pointer to second int64_t array (read-only)
 * @param len Length of arrays (must be equal)
 * @return 0 on success, -1 on error (null pointers or len=0)
 */
int zhar_vector_add_i64(int64_t* a, const int64_t* b, size_t len);

/**
 * Vector addition for double (in-place: result stored in a)
 * 
 * @param a Pointer to first double array (modified in-place)
 * @param b Pointer to second double array (read-only)
 * @param len Length of arrays (must be equal)
 * @return 0 on success, -1 on error (null pointers or len=0)
 */
int zhar_vector_add_f64(double* a, const double* b, size_t len);

/**
 * Vector addition for int64_t (out-of-place: result stored in out)
 * 
 * @param a Pointer to first int64_t array
 * @param b Pointer to second int64_t array
 * @param out Pointer to output int64_t array
 * @param len Length of arrays (must be equal)
 * @return 0 on success, -1 on error
 */
int zhar_vector_add_i64_out(const int64_t* a, const int64_t* b, int64_t* out, size_t len);

/**
 * Vector addition for double (out-of-place: result stored in out)
 * 
 * @param a Pointer to first double array
 * @param b Pointer to second double array
 * @param out Pointer to output double array
 * @param len Length of arrays (must be equal)
 * @return 0 on success, -1 on error
 */
int zhar_vector_add_f64_out(const double* a, const double* b, double* out, size_t len);

#ifdef __cplusplus
}
#endif

#endif // ZHAR_CPP_CORE_H


