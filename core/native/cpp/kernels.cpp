// -*- coding: utf-8 -*-
// core/native/cpp/kernels.cpp
#include <cmath>
#include <cstdint>
#ifdef _OPENMP
#include <omp.h>
#endif

extern "C" {

// In-place ReLU върху float32 буфер
void ZharReluInplaceF32(float* x, int n) {
  #pragma omp parallel for if(n>32768)
  for (int i=0;i<n;i++) if (x[i] < 0.f) x[i]=0.f;
}

// C = A(MxK) @ B(KxN), всички са row-major, float32
void ZharMatmulF32(const float* A, const float* B, float* C,
                   int M, int K, int N) {
  #pragma omp parallel for collapse(2) if(M*N>4096)
  for (int i=0;i<M;i++) {
    for (int j=0;j<N;j++) {
      float sum = 0.f;
      const int arow = i*K;
      const int bcol = j;
      for (int t=0;t<K;t++) sum += A[arow + t] * B[t*N + j];
      C[i*N + j] = sum;
    }
  }
}

} // extern "C"
