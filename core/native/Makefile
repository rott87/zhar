all: cpp go

cpp:
	$(CXX) -O3 -DNDEBUG -fPIC -shared -march=native -fopenmp \
	    -Icpp -std=c++14 \
	    cpp/kernels.cpp cpp/zhar_safe_kernels.cpp \
	    -o cpp/libzhar_cpp_kernels.so

cpp-debug:
	$(CXX) -O0 -g -fPIC -shared -fopenmp \
	    -Icpp -std=c++14 -DDEBUG \
	    -fsanitize=address -fno-omit-frame-pointer \
	    cpp/kernels.cpp cpp/zhar_safe_kernels.cpp \
	    -o cpp/libzhar_cpp_kernels_debug.so

go:
	cd go && go build -buildmode=c-shared -o libzhar_go_kernels.so kernels.go

clean:
	rm -f cpp/libzhar_cpp_kernels.so go/libzhar_go_kernels.so go/libzhar_go_kernels.h

test: all
	python3 -c "from ffi import *; print('Backend:', BACKEND); import numpy as np; A=np.random.rand(100,100).astype(np.float32); B=np.random.rand(100,100).astype(np.float32); C=matmul_f32(A,B); print('Matmul test passed, shape:', C.shape)"

benchmark:
	@echo "Бенчмарк на native kernels..."
	python3 -c "import time, numpy as np; from ffi import *; A=np.random.rand(512,512).astype(np.float32); B=np.random.rand(512,512).astype(np.float32); start=time.time(); C=matmul_f32(A,B); elapsed=time.time()-start; print(f'Backend: {BACKEND}, 512x512 matmul: {elapsed:.4f}s')"

.PHONY: all cpp go clean test benchmark
