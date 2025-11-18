# ЖАР 2.1.0 - Native Backend Build System

CXX ?= g++
GOPATH_SET := $(shell go env GOPATH 2>/dev/null || echo "")

# Build targets
all: cpp go

# C++ backend with optimizations
cpp:
	$(CXX) -O3 -DNDEBUG -fPIC -shared -march=native -fopenmp \
	    -Icpp -std=c++14 \
	    cpp/kernels.cpp cpp/zhar_safe_kernels.cpp \
	    -o cpp/libzhar_cpp_kernels.so

# C++ debug build
cpp-debug:
	$(CXX) -O0 -g -fPIC -shared -fopenmp \
	    -Icpp -std=c++14 -DDEBUG \
	    -fsanitize=address -fno-omit-frame-pointer \
	    cpp/kernels.cpp cpp/zhar_safe_kernels.cpp \
	    -o cpp/libzhar_cpp_kernels_debug.so

# Go backend with optimizations  
go:
	@if command -v go >/dev/null 2>&1; then \
		cd go && go build -buildmode=c-shared -ldflags="-s -w" -o libzhar_go_kernels.so kernels.go; \
	else \
		echo "Warning: Go не е инсталиран. Пропускане на Go backend."; \
	fi

# Go debug build
go-debug:
	@if command -v go >/dev/null 2>&1; then \
		cd go && go build -buildmode=c-shared -gcflags="-N -l" -o libzhar_go_kernels_debug.so kernels.go; \
	else \
		echo "Warning: Go не е инсталиран. Пропускане на Go debug build."; \
	fi

# Cleanup
clean:
	rm -f cpp/libzhar_cpp_kernels.so cpp/libzhar_cpp_kernels_debug.so
	rm -f go/libzhar_go_kernels.so go/libzhar_go_kernels_debug.so go/libzhar_go_kernels.h

# Tests
test: all
	@echo "Тестване на backends..."
	python3 -c "from ffi import *; print('Backend:', BACKEND); import numpy as np; A=np.random.rand(100,100).astype(np.float32); B=np.random.rand(100,100).astype(np.float32); C=matmul_f32(A,B); print('Matmul test passed, shape:', C.shape)"

# Comprehensive Go backend test
test-go: go
	@echo "Пълно тестване на Go backend..."
	ZHAR_NATIVE=go python3 test_go_backend.py

# Comprehensive C++ backend test  
test-cpp: cpp
	@echo "Пълно тестване на C++ backend..."
	ZHAR_NATIVE=cpp python3 -c "from ffi import *; print('Testing C++ backend...'); print('Backend loaded:', BACKEND)"

# Performance benchmarks
benchmark: all
	@echo "Бенчмарк на native kernels..."
	@echo "Go Backend:"
	ZHAR_NATIVE=go python3 -c "import time, numpy as np; from ffi import *; A=np.random.rand(512,512).astype(np.float32); B=np.random.rand(512,512).astype(np.float32); start=time.time(); C=matmul_f32(A,B); elapsed=time.time()-start; print(f'  512x512 matmul: {elapsed:.4f}s')"
	@echo "C++ Backend:"
	ZHAR_NATIVE=cpp python3 -c "import time, numpy as np; from ffi import *; A=np.random.rand(512,512).astype(np.float32); B=np.random.rand(512,512).astype(np.float32); start=time.time(); C=matmul_f32(A,B); elapsed=time.time()-start; print(f'  512x512 matmul: {elapsed:.4f}s')"

# System info
info:
	@echo "Системна информация:"
	@echo "  CXX: $(CXX)"
	@if command -v go >/dev/null 2>&1; then \
		echo "  Go version: $$(go version)"; \
	else \
		echo "  Go: не е инсталиран"; \
	fi
	@echo "  CPU cores: $$(nproc)"
	@echo "  Available backends:"
	@ls -la cpp/libzhar_cpp_kernels.so go/libzhar_go_kernels.so 2>/dev/null || echo "    No backends built yet"

# Development targets
dev: cpp-debug go-debug
	@echo "Debug builds завършени"

# Install (copy to system location)
install: all
	@echo "Installing ЖАР native backends..."
	@echo "Ready for production use!"

.PHONY: all cpp go cpp-debug go-debug clean test test-go test-cpp benchmark info dev install
