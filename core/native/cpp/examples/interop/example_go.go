package main

// Example: Using ЖАР from Go
// See bindings/go/README.md for full implementation

/*
#cgo CFLAGS: -I/usr/local/include
#cgo LDFLAGS: -L/usr/local/lib -lzhar_cpp_core
#include "ffi/c_abi.h"
#include <stdlib.h>
*/
import "C"
import (
	"fmt"
	"log"
	"unsafe"
)

func main() {
	source := `
		нека x = 10
		нека y = 20
		печат x + y
	`
	
	// Create compiler
	compiler := C.zhar_compiler_create()
	if compiler == nil {
		log.Fatal("Failed to create compiler")
	}
	defer C.zhar_compiler_destroy(compiler)
	
	// Compile
	cSource := C.CString(source)
	defer C.free(unsafe.Pointer(cSource))
	
	resultHandle := C.zhar_compile(compiler, cSource)
	if resultHandle == nil {
		log.Fatal("Compilation failed")
	}
	defer C.zhar_result_destroy(resultHandle)
	
	result := C.zhar_result_get(resultHandle)
	if result.success == 0 {
		error := result.error
		errorMsg := C.GoString(error.message)
		log.Fatalf("Compilation error: %s", errorMsg)
	}
	
	// Execute
	program := result.program
	defer C.zhar_program_destroy(program)
	
	execResult := C.zhar_program_execute(program)
	if execResult != 0 {
		log.Fatal("Execution failed")
	}
	
	// Serialize
	bufferSize := 1024 * 1024 // 1MB
	buffer := make([]byte, bufferSize)
	
	size := C.zhar_v3_zir_serialize(
		program,
		(*C.uint8_t)(unsafe.Pointer(&buffer[0])),
		C.size_t(bufferSize),
	)
	
	if size == 0 {
		log.Fatal("Serialization failed")
	}
	
	fmt.Printf("Serialized size: %d bytes\n", size)
	fmt.Printf("Version: %s\n", C.GoString(C.zhar_version()))
}


