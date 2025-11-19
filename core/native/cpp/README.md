# ЖАР C++ Kernels Documentation

## 📚 Преглед

ЖАР C++ Kernels е high-performance математическа библиотека, предоставяща optimized операции за machine learning и scientific computing приложения. Библиотеката използва съвременни C++ техники включително RAII memory management, OpenMP parallelization и SIMD optimizations.

## What's New (v2.2.24)

- ✅ **Версия 2.2.24** – `CMakeLists.txt` и `zhar_version()` отразяват актуалната версия на ядрото и shared library артефактите.
- ✅ **TypeChecker roadmap** – всички TODO коментари са заменени с конкретни планове за option types, iterable inference, function signatures и return проверки.
- ✅ **ZIR serialization план** – `ir/zir/zir.cpp` описва предстоящите binary/JSON формати и валидации, което улеснява tooling-а.
- ✅ **FFI бележки** – бъдещата конверсия на note съобщения е документирана, за да се осигури по-богато error reporting.
  - Детайли: `core/native/cpp/CPP_STABILIZATION_V2.2.24.md`

## 🏗️ Архитектура

### Основни компоненти

1. **Core Kernels** (`kernels.cpp`)
   - Основни математически операции
   - Matrix multiplication, activations
   - Error handling с return codes

2. **Safe Kernels** (`zhar_safe_kernels.cpp`)  
   - RAII-based операции
   - Memory overlap detection
   - Automatic buffer management

3. **Memory Management** (`zhar_memory.hpp`)
   - RAII templates за safe memory handling
   - Thread-local memory pools
   - Aligned buffer allocation

4. **FFI Interface** (`ffi.py`)
   - Python bindings чрез ctypes
   - Automatic fallback to NumPy
   - Error propagation

## ⚡ Performance Features

### Parallelization
- **OpenMP** за multi-threading
- Automatic thread scaling based на problem size
- Configurable thread counts

### Memory Optimization  
- **Aligned memory allocation** (32-byte alignment)
- **Memory pooling** за frequent allocations
- **Cache-friendly** memory access patterns

### SIMD Support
- **Auto-vectorization** чрез compiler flags
- **Cache line optimization** в loops
- **Branch-free** implementations където е възможно

## 🔧 Build System

### CMake (Recommended)

```bash
# Debug build
mkdir build-debug && cd build-debug
cmake -DCMAKE_BUILD_TYPE=Debug ..
make -j$(nproc)

# Release build  
mkdir build-release && cd build-release
cmake -DCMAKE_BUILD_TYPE=Release ..
make -j$(nproc)

# Run tests
make run_tests

# Benchmark
make benchmark
```

### Legacy Makefile

```bash
# Release build
make cpp

# Debug build с AddressSanitizer  
make cpp-debug

# Test
make test

# Benchmark
make benchmark
```

## 📖 API Reference

### Basic Operations

#### Matrix Multiplication
```c
ZharStatus ZharMatmulF32(const float* A, const float* B, float* C,
                         int M, int K, int N);
```
- **A**: Input matrix M×K (row-major)
- **B**: Input matrix K×N (row-major) 
- **C**: Output matrix M×N (row-major)
- **Returns**: ZHAR_SUCCESS или error code

#### ReLU Activation
```c
ZharStatus ZharReluInplaceF32(float* x, int n);
```
- **x**: Input/output buffer
- **n**: Number of elements
- **Returns**: ZHAR_SUCCESS или error code

### Advanced Operations

#### Softmax
```c
ZharStatus ZharSoftmaxF32(const float* x, float* output, 
                          int batch_size, int features);
```
- Numerically stable softmax с max subtraction
- Per-batch normalization

#### Layer Normalization
```c
ZharStatus ZharLayerNormF32(const float* x, const float* gamma, const float* beta,
                            float* output, int batch_size, int features, float eps);
```
- Optional scale (gamma) и bias (beta) parameters
- Configurable epsilon за numerical stability

#### Batch Matrix Multiplication
```c
ZharStatus ZharBatchMatmulF32(const float* A, const float* B, float* C,
                              int batch_size, int M, int K, int N);
```
- Parallel batch processing
- Memory-efficient implementation

### Safe Operations (RAII)

#### Safe Matrix Multiplication
```c
ZharStatus ZharSafeMatmulF32(const float* A, const float* B, float* C,
                             int M, int K, int N);
```
- Automatic memory overlap detection
- Temporary buffer allocation when needed
- Exception safety guaranteed

#### 2D Convolution
```c
ZharStatus ZharConv2DF32(const float* input, const float* kernel, float* output,
                         int input_h, int input_w, int input_c,
                         int kernel_h, int kernel_w, int output_c,
                         int stride_h, int stride_w,
                         int pad_h, int pad_w);
```
- Standard 2D convolution с padding и stride
- Optimized for common kernel sizes

### Utility Functions

#### Version Information
```c
void ZharGetVersion(int* major, int* minor, int* patch);
```

#### Threading Control  
```c
ZharStatus ZharSetNumThreads(int num_threads);
void ZharGetThreadingInfo(int* max_threads, int* is_openmp_enabled);
```

#### Error Handling
```c
const char* ZharGetStatusString(ZharStatus status);
```

## 🐍 Python Interface

### Основни функции

```python
from core.native.ffi import *

# Matrix multiplication
A = np.random.rand(100, 50).astype(np.float32)
B = np.random.rand(50, 75).astype(np.float32)  
C = matmul_f32(A, B)

# ReLU activation
X = np.array([[-1, 0, 1, 2]], dtype=np.float32)
R = relu_inplace_f32(X)  # Returns [0, 0, 1, 2]
```

### Разширени функции

```python
# Softmax
logits = np.random.randn(32, 10).astype(np.float32)
probs = softmax_f32(logits)  # Shape: (32, 10), rows sum to 1

# Layer normalization
features = np.random.randn(16, 128).astype(np.float32)
normalized = layer_norm_f32(features, eps=1e-5)  # Mean=0, Std=1

# Batch matrix multiplication  
A_batch = np.random.rand(8, 64, 32).astype(np.float32)
B_batch = np.random.rand(8, 32, 48).astype(np.float32)
C_batch = batch_matmul_f32(A_batch, B_batch)  # Shape: (8, 64, 48)
```

### Конфигурация

```python
# Get backend information
backend_name = BACKEND  # "cpp" или "go"
version = get_version()  # (major, minor, patch)

# Set thread count
success = set_num_threads(4)  # Use 4 threads
```

## 🚀 Performance Guide

### Оптимални размери

- **Small matrices** (< 64×64): Single-threaded е по-бърз
- **Medium matrices** (64×64 to 512×512): Multi-threading helps
- **Large matrices** (> 512×512): Full parallelization

### Memory Layout

```python
# Предпочитан layout - C-contiguous (row-major)
A = np.ascontiguousarray(A, dtype=np.float32)

# Избягвайте frequent copying
X = X.astype(np.float32, copy=False)  # In-place ако е възможно
```

### Thread Configuration

```python
import os
# Environment variable
os.environ['ZHAR_WORKERS'] = '8'

# Runtime configuration
set_num_threads(0)  # Auto (recommended)
set_num_threads(4)  # Fixed count
```

## 🧪 Testing

### Unit Tests
```bash
python test_cpp_stability.py
```

### Performance Tests
```bash
cd core/native && make benchmark
```

### Memory Safety Tests
```bash
# Build debug version
make cpp-debug

# Set environment
export LD_LIBRARY_PATH=./cpp:$LD_LIBRARY_PATH

# Run with AddressSanitizer
python test_cpp_stability.py
```

## 🔍 Troubleshooting

### Common Issues

1. **CompilationError**: Check compiler и OpenMP availability
```bash
gcc --version
gcc -fopenmp test.c  # Test OpenMP
```

2. **ImportError**: Check library path
```bash
export LD_LIBRARY_PATH=/path/to/zhar/core/native/cpp:$LD_LIBRARY_PATH
```

3. **Performance Issues**: Verify OpenMP
```python
from core.native.ffi import *
backend, lib = _load_backend()
print(f"Backend: {backend}")
# Should show "cpp" и не "None"
```

### Debug Build

За debugging използвайте debug build:
```bash
make cpp-debug
# или
cmake -DCMAKE_BUILD_TYPE=Debug ..
```

## 🔮 Future Development

### Планирани подобрения

1. **AVX/SSE optimizations** за specific операции
2. **GPU support** чрез CUDA/OpenCL
3. **More ML operations** - conv3d, attention, etc.
4. **Memory compression** за large tensors
5. **Distributed computing** support

### Contribution Guidelines

1. **Code style**: Follow C++14 standards
2. **Testing**: Add tests за нови features  
3. **Documentation**: Update този документ
4. **Performance**: Benchmark нови операции

## 📄 License

ЖАР C++ Kernels е part of ЖАР 2.0 project.
See main project license за details.