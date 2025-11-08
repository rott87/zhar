// -*- coding: utf-8 -*-
// core/native/go/kernels_enhanced.go
// ЖАР Native Go Kernels - Стабилизирано ядро v2.1.0 (Enhanced)
package main

/*
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

// ZharStatus codes  
typedef enum {
    ZHAR_SUCCESS = 0,
    ZHAR_ERROR_INVALID_INPUT = 1,
    ZHAR_ERROR_NULL_POINTER = 2,
    ZHAR_ERROR_DIMENSION_MISMATCH = 3,
    ZHAR_ERROR_MEMORY = 4,
    ZHAR_ERROR_NOT_IMPLEMENTED = 5
} ZharStatus;
*/
import "C"
import (
	"fmt"
	"math"
	"runtime"
	"strings"
	"sync"
	"unsafe"
)

// Utility functions for memory management
func f32Slice(ptr *C.float, n int) []float32 {
	if ptr == nil || n <= 0 {
		return nil
	}
	return (*[1 << 30]float32)(unsafe.Pointer(ptr))[:n:n]
}

// Version information
const (
	MAJOR_VERSION = 2
	MINOR_VERSION = 1
	PATCH_VERSION = 0
)

//export ZharGetVersion
func ZharGetVersion(major, minor, patch *C.int) {
	if major != nil {
		*major = MAJOR_VERSION
	}
	if minor != nil {
		*minor = MINOR_VERSION
	}
	if patch != nil {
		*patch = PATCH_VERSION
	}
}

// Thread management
var numThreads int = runtime.NumCPU()

//export ZharSetNumThreads
func ZharSetNumThreads(n C.int) C.int {
	if int(n) > 0 && int(n) <= runtime.NumCPU()*2 {
		numThreads = int(n)
		return 0 // ZHAR_SUCCESS
	}
	return 1 // ZHAR_ERROR_INVALID_INPUT
}

//export ZharSetProcs
func ZharSetProcs(n C.int) C.int {
	if int(n) > 0 && int(n) <= runtime.NumCPU()*2 {
		runtime.GOMAXPROCS(int(n))
		return 0 // ZHAR_SUCCESS
	}
	return 1 // ZHAR_ERROR_INVALID_INPUT
}

//export ZharReluInplaceF32
func ZharReluInplaceF32(x *C.float, n C.int) C.int {
	if x == nil || n <= 0 {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	sl := f32Slice(x, int(n))
	if sl == nil {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	workers := numThreads
	if workers > runtime.GOMAXPROCS(0) {
		workers = runtime.GOMAXPROCS(0)
	}
	
	chunk := (len(sl) + workers - 1) / workers
	if chunk < 1000 {
		// For small arrays, use single thread
		for i := range sl {
			if sl[i] < 0 {
				sl[i] = 0
			}
		}
		return 0 // ZHAR_SUCCESS
	}
	
	var wg sync.WaitGroup
	for i := 0; i < len(sl); i += chunk {
		j := i + chunk
		if j > len(sl) {
			j = len(sl)
		}
		wg.Add(1)
		go func(a, b int) {
			defer wg.Done()
			for k := a; k < b; k++ {
				if sl[k] < 0 {
					sl[k] = 0
				}
			}
		}(i, j)
	}
	wg.Wait()
	return 0 // ZHAR_SUCCESS
}

//export ZharMatmulF32
func ZharMatmulF32(a *C.float, b *C.float, c *C.float, M, K, N C.int) C.int {
	if a == nil || b == nil || c == nil || M <= 0 || K <= 0 || N <= 0 {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	m, k, n := int(M), int(K), int(N)
	A := f32Slice(a, m*k)
	B := f32Slice(b, k*n)
	Cc := f32Slice(c, m*n)
	
	if A == nil || B == nil || Cc == nil {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}

	workers := numThreads
	if workers > runtime.GOMAXPROCS(0) {
		workers = runtime.GOMAXPROCS(0)
	}
	
	// Optimize based on size
	if m*n < 1000 {
		// Use single threaded for very small matrices
		for i := 0; i < m; i++ {
			for j := 0; j < n; j++ {
				sum := float32(0)
				for t := 0; t < k; t++ {
					sum += A[i*k+t] * B[t*n+j]
				}
				Cc[i*n+j] = sum
			}
		}
		return 0 // ZHAR_SUCCESS
	}
	
	// Use parallel processing for larger matrices
	rows := (m + workers - 1) / workers
	if rows < 1 {
		rows = 1
	}
	
	var wg sync.WaitGroup
	for r0 := 0; r0 < m; r0 += rows {
		r1 := r0 + rows
		if r1 > m {
			r1 = m
		}
		wg.Add(1)
		go func(rs, re int) {
			defer wg.Done()
			// Cache-friendly implementation
			for i := rs; i < re; i++ {
				iRowOffset := i * n
				for j := 0; j < n; j++ {
					sum := float64(0) // Use higher precision for accumulation
					iK := i * k
					for t := 0; t < k; t++ {
						sum += float64(A[iK+t]) * float64(B[t*n+j])
					}
					Cc[iRowOffset+j] = float32(sum)
				}
			}
		}(r0, r1)
	}
	wg.Wait()
	return 0 // ZHAR_SUCCESS
}

//export ZharSoftmaxF32
func ZharSoftmaxF32(input *C.float, output *C.float, batch_size, features C.int) C.int {
	if input == nil || output == nil || batch_size <= 0 || features <= 0 {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	bs, feat := int(batch_size), int(features)
	inSlice := f32Slice(input, bs*feat)
	outSlice := f32Slice(output, bs*feat)
	
	if inSlice == nil || outSlice == nil {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	// Process each batch item
	for b := 0; b < bs; b++ {
		offset := b * feat
		
		// Find max for numerical stability
		maxVal := inSlice[offset]
		for i := 1; i < feat; i++ {
			if inSlice[offset+i] > maxVal {
				maxVal = inSlice[offset+i]
			}
		}
		
		// Compute exp and sum
		var sum float32
		for i := 0; i < feat; i++ {
			exp_val := float32(exp64(float64(inSlice[offset+i] - maxVal)))
			outSlice[offset+i] = exp_val
			sum += exp_val
		}
		
		// Normalize
		if sum > 0 {
			for i := 0; i < feat; i++ {
				outSlice[offset+i] /= sum
			}
		}
	}
	
	return 0 // ZHAR_SUCCESS
}

//export ZharLayerNormF32
func ZharLayerNormF32(input *C.float, gamma *C.float, beta *C.float, output *C.float, batch_size, features C.int, eps C.float) C.int {
	if input == nil || output == nil || batch_size <= 0 || features <= 0 {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	bs, feat := int(batch_size), int(features)
	epsilon := float32(eps)
	inSlice := f32Slice(input, bs*feat)
	outSlice := f32Slice(output, bs*feat)
	
	if inSlice == nil || outSlice == nil {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	var gammaSlice, betaSlice []float32
	if gamma != nil {
		gammaSlice = f32Slice(gamma, feat)
	}
	if beta != nil {
		betaSlice = f32Slice(beta, feat)
	}
	
	// Process each batch item
	for b := 0; b < bs; b++ {
		offset := b * feat
		
		// Compute mean
		var mean float32
		for i := 0; i < feat; i++ {
			mean += inSlice[offset+i]
		}
		mean /= float32(feat)
		
		// Compute variance
		var variance float32
		for i := 0; i < feat; i++ {
			diff := inSlice[offset+i] - mean
			variance += diff * diff
		}
		variance /= float32(feat)
		
		// Normalize
		std := float32(sqrt64(float64(variance + epsilon)))
		for i := 0; i < feat; i++ {
			normalized := (inSlice[offset+i] - mean) / std
			
			// Apply gamma and beta if provided
			if gammaSlice != nil {
				normalized *= gammaSlice[i]
			}
			if betaSlice != nil {
				normalized += betaSlice[i]
			}
			
			outSlice[offset+i] = normalized
		}
	}
	
	return 0 // ZHAR_SUCCESS
}

//export ZharBatchMatmulF32
func ZharBatchMatmulF32(a *C.float, b *C.float, c *C.float, batch_size, M, K, N C.int) C.int {
	if a == nil || b == nil || c == nil || batch_size <= 0 || M <= 0 || K <= 0 || N <= 0 {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	bs, m, k, n := int(batch_size), int(M), int(K), int(N)
	batchMatrixSize := m * k
	batchOutputSize := m * n
	batchBSize := k * n
	
	A := f32Slice(a, bs*batchMatrixSize)
	B := f32Slice(b, bs*batchBSize)
	Cc := f32Slice(c, bs*batchOutputSize)
	
	if A == nil || B == nil || Cc == nil {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}

	workers := numThreads
	if workers > runtime.GOMAXPROCS(0) {
		workers = runtime.GOMAXPROCS(0)
	}
	
	// Process batches in parallel
	batchesPerWorker := (bs + workers - 1) / workers
	if batchesPerWorker < 1 {
		batchesPerWorker = 1
	}
	
	var wg sync.WaitGroup
	for b0 := 0; b0 < bs; b0 += batchesPerWorker {
		b1 := b0 + batchesPerWorker
		if b1 > bs {
			b1 = bs
		}
		wg.Add(1)
		go func(batchStart, batchEnd int) {
			defer wg.Done()
			for b := batchStart; b < batchEnd; b++ {
				aOffset := b * batchMatrixSize
				bOffset := b * batchBSize
				cOffset := b * batchOutputSize
				
				// Matrix multiply for this batch
				for i := 0; i < m; i++ {
					for j := 0; j < n; j++ {
						sum := float64(0)
						for t := 0; t < k; t++ {
							aIdx := aOffset + i*k + t
							bIdx := bOffset + t*n + j
							sum += float64(A[aIdx]) * float64(B[bIdx])
						}
						Cc[cOffset+i*n+j] = float32(sum)
					}
				}
			}
		}(b0, b1)
	}
	wg.Wait()
	return 0 // ZHAR_SUCCESS
}

//export ZharProcessNumberArray
func ZharProcessNumberArray(numbers_ptr unsafe.Pointer, length C.int, result_ptr unsafe.Pointer) C.int {
	if numbers_ptr == nil || result_ptr == nil || length <= 0 {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	// Convert C pointers to Go float32 slices
	numbers := (*[1 << 30]float32)(numbers_ptr)[:length:length]
	result := (*[1 << 30]float32)(result_ptr)[:length:length]
	
	// Process numbers - apply mathematical transformations optimized for ЖАР
	workers := numThreads
	if workers > runtime.GOMAXPROCS(0) {
		workers = runtime.GOMAXPROCS(0)
	}
	
	chunk := (int(length) + workers - 1) / workers
	if chunk < 100 {
		// Single thread for small arrays
		for i := 0; i < int(length); i++ {
			// ЖАР-specific processing: enhanced mathematical operations
			val := numbers[i]
			result[i] = float32(math.Sqrt(math.Abs(float64(val)))) + val*val*0.1
		}
		return 0
	}
	
	// Parallel processing
	var wg sync.WaitGroup
	for i := 0; i < int(length); i += chunk {
		j := i + chunk
		if j > int(length) {
			j = int(length)
		}
		wg.Add(1)
		go func(start, end int) {
			defer wg.Done()
			for k := start; k < end; k++ {
				val := numbers[k]
				result[k] = float32(math.Sqrt(math.Abs(float64(val)))) + val*val*0.1
			}
		}(i, j)
	}
	wg.Wait()
	return 0 // ZHAR_SUCCESS
}

//export ZharStringOperations
func ZharStringOperations(input_ptr *C.char, input_len C.int, output_ptr *C.char, output_size C.int) C.int {
	if input_ptr == nil || output_ptr == nil || input_len <= 0 || output_size <= 0 {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	// Convert C string to Go string (with Bulgarian Unicode support)
	input := C.GoStringN(input_ptr, input_len)
	
	var result string
	operation := 1 // Default: lowercase operation
	
	switch operation {
	case 0: // Convert to uppercase (Bulgarian support)
		result = strings.ToUpper(input)
	case 1: // Convert to lowercase (Bulgarian support)  
		result = strings.ToLower(input)
	case 2: // Reverse string (Unicode-aware for Cyrillic)
		runes := []rune(input)
		for i, j := 0, len(runes)-1; i < j; i, j = i+1, j-1 {
			runes[i], runes[j] = runes[j], runes[i]
		}
		result = string(runes)
	case 3: // Get string length in runes (for Bulgarian characters)
		result = fmt.Sprintf("%d", len([]rune(input)))
	case 4: // Check if string contains Bulgarian characters
		containsBulgarian := false
		for _, r := range input {
			if r >= 0x0400 && r <= 0x04FF { // Cyrillic block
				containsBulgarian = true
				break
			}
		}
		if containsBulgarian {
			result = "bulgarian"
		} else {
			result = "latin"
		}
	default:
		result = strings.ToLower(input) // Default fallback
	}
	
	// Copy result back to C memory
	resultBytes := []byte(result)
	maxLen := int(output_size) // Use output buffer size as limit
	
	if len(resultBytes) >= maxLen {
		return 4 // ZHAR_ERROR_MEMORY (buffer too small)
	}
	
	// Copy to output buffer
	outputSlice := (*[1 << 30]byte)(unsafe.Pointer(output_ptr))[:maxLen:maxLen]
	copy(outputSlice, resultBytes)
	if len(resultBytes) < maxLen {
		outputSlice[len(resultBytes)] = 0 // Null terminator
	}
	
	return 0 // ZHAR_SUCCESS
}

//export ZharGetStatusString
func ZharGetStatusString(status C.int) *C.char {
	var message string
	switch status {
	case 0:
		message = "Успех"
	case 1:
		message = "Грешка: Невалиден вход"
	case 2:
		message = "Грешка: Нулев указател"
	case 3:
		message = "Грешка: Несъответствие в размерите"
	case 4:
		message = "Грешка: Памет"
	case 5:
		message = "Грешка: Не е имплементирано"
	default:
		message = "Неизвестна грешка"
	}
	return C.CString(message)
}

// Advanced ML operations for ЖАР

//export ZharDropoutF32
func ZharDropoutF32(input *C.float, output *C.float, mask *C.float, length C.int, dropout_rate C.float) C.int {
	if input == nil || output == nil || mask == nil || length <= 0 {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	rate := float32(dropout_rate)
	if rate < 0 || rate >= 1 {
		return 1 // ZHAR_ERROR_INVALID_INPUT
	}
	
	inputSlice := f32Slice(input, int(length))
	outputSlice := f32Slice(output, int(length))
	maskSlice := f32Slice(mask, int(length))
	
	if inputSlice == nil || outputSlice == nil || maskSlice == nil {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	scale := 1.0 / (1.0 - rate)
	
	for i := 0; i < int(length); i++ {
		if maskSlice[i] > rate {
			outputSlice[i] = inputSlice[i] * scale
		} else {
			outputSlice[i] = 0
		}
	}
	
	return 0 // ZHAR_SUCCESS
}

//export ZharBatchNormF32
func ZharBatchNormF32(input *C.float, gamma *C.float, beta *C.float, output *C.float, batch_size, channels C.int, eps C.float) C.int {
	if input == nil || output == nil || batch_size <= 0 || channels <= 0 {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	bs, ch := int(batch_size), int(channels)
	epsilon := float32(eps)
	
	inputSlice := f32Slice(input, bs*ch)
	outputSlice := f32Slice(output, bs*ch)
	
	if inputSlice == nil || outputSlice == nil {
		return 2 // ZHAR_ERROR_NULL_POINTER
	}
	
	var gammaSlice, betaSlice []float32
	if gamma != nil {
		gammaSlice = f32Slice(gamma, ch)
	}
	if beta != nil {
		betaSlice = f32Slice(beta, ch)
	}
	
	// Compute mean and variance per channel
	means := make([]float32, ch)
	variances := make([]float32, ch)
	
	// Compute means
	for c := 0; c < ch; c++ {
		var sum float32
		for b := 0; b < bs; b++ {
			sum += inputSlice[b*ch+c]
		}
		means[c] = sum / float32(bs)
	}
	
	// Compute variances
	for c := 0; c < ch; c++ {
		var sum float32
		for b := 0; b < bs; b++ {
			diff := inputSlice[b*ch+c] - means[c]
			sum += diff * diff
		}
		variances[c] = sum / float32(bs)
	}
	
	// Normalize
	for b := 0; b < bs; b++ {
		for c := 0; c < ch; c++ {
			idx := b*ch + c
			normalized := (inputSlice[idx] - means[c]) / float32(math.Sqrt(float64(variances[c]+epsilon)))
			
			if gammaSlice != nil {
				normalized *= gammaSlice[c]
			}
			if betaSlice != nil {
				normalized += betaSlice[c]
			}
			
			outputSlice[idx] = normalized
		}
	}
	
	return 0 // ZHAR_SUCCESS
}

// Helper functions for mathematical operations
func exp64(x float64) float64 {
	// Fast approximate exp for performance
	if x > 80 {
		return 3.4028235e+38 // Approximate float32 max
	}
	if x < -80 {
		return 0
	}
	
	// Use Go's math package for accuracy
	return math.Exp(x)
}

func sqrt64(x float64) float64 {
	return math.Sqrt(x)
}

func main() {}