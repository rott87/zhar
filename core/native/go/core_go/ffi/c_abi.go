// Package ffi provides C ABI interface for ЖАР Go core
package ffi

/*
#include <stdint.h>
#include <stdlib.h>

typedef struct {
    uint8_t* data;
    size_t length;
} ZharBuffer;

typedef struct {
    int success;
    ZharBuffer error_message;
    void* result;
} ZharResult;
*/
import "C"
import (
	"unsafe"
	"github.com/zhar-lang/zhar/core/native/go/core_go/embed"
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
)

//export zhar_go_eval_ir
func zhar_go_eval_ir(buffer *C.uint8_t, length C.size_t) *C.ZharResult {
	// This is a placeholder - actual implementation would deserialize IR
	// For now, return error
	result := (*C.ZharResult)(C.malloc(C.size_t(unsafe.Sizeof(C.ZharResult{}))))
	result.success = 0
	result.error_message.data = C.CString("IR deserialization not yet implemented")
	result.error_message.length = C.size_t(len("IR deserialization not yet implemented"))
	result.result = nil
	return result
}

//export zhar_go_version
func zhar_go_version() *C.char {
	return C.CString(embed.Version)
}

//export zhar_go_free_result
func zhar_go_free_result(result *C.ZharResult) {
	if result != nil {
		if result.error_message.data != nil {
			C.free(unsafe.Pointer(result.error_message.data))
		}
		C.free(unsafe.Pointer(result))
	}
}

// EvalIRFromBuffer evaluates IR from a C buffer
func EvalIRFromBuffer(data []byte) (*embed.Value, error) {
	// Placeholder - would deserialize IR and execute
	return nil, nil
}

