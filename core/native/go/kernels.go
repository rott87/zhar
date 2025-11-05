// -*- coding: utf-8 -*-
// core/native/go/kernels.go
package main

/*
#include <stdint.h>
*/
import "C"
import (
	"runtime"
	"sync"
	"unsafe"
)

func f32Slice(ptr *C.float, n int) []float32 {
	return (*[1 << 30]float32)(unsafe.Pointer(ptr))[:n:n]
}

//export ZharSetProcs
func ZharSetProcs(n C.int) { // по избор: контрол на нишките от Python
	if int(n) > 0 {
		runtime.GOMAXPROCS(int(n))
	}
}

//export ZharReluInplaceF32
func ZharReluInplaceF32(x *C.float, n C.int) {
	sl := f32Slice(x, int(n))
	workers := runtime.GOMAXPROCS(0)
	chunk := (len(sl) + workers - 1) / workers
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
}

//export ZharMatmulF32
func ZharMatmulF32(a *C.float, b *C.float, c *C.float, M, K, N C.int) {
	m, k, n := int(M), int(K), int(N)
	A := f32Slice(a, m*k)
	B := f32Slice(b, k*n)
	Cc := f32Slice(c, m*n)

	workers := runtime.GOMAXPROCS(0)
	rows := (m + workers - 1) / workers
	var wg sync.WaitGroup
	for r0 := 0; r0 < m; r0 += rows {
		r1 := r0 + rows
		if r1 > m {
			r1 = m
		}
		wg.Add(1)
		go func(rs, re int) {
			defer wg.Done()
			for i := rs; i < re; i++ {
				for j := 0; j < n; j++ {
					sum := float32(0)
					ai := i * k
					for t := 0; t < k; t++ {
						sum += A[ai+t] * B[t*n+j]
					}
					Cc[i*n+j] = sum
				}
			}
		}(r0, r1)
	}
	wg.Wait()
}

func main() {}
