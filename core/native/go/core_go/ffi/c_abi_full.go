// Package ffi provides full C ABI interface for ЖАР Go core
package ffi

/*
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    uint8_t* data;
    size_t length;
} ZharBuffer;

typedef struct {
    int success;
    ZharBuffer error_message;
    void* result;
} ZharResult;

typedef struct {
    uint8_t type;
    union {
        int64_t int_value;
        double float_value;
        uint8_t bool_value;
        ZharBuffer string_value;
        void* array_value;
        void* map_value;
    } data;
} ZharValue;

typedef enum {
    ZHAR_VALUE_NONE = 0,
    ZHAR_VALUE_INT = 1,
    ZHAR_VALUE_FLOAT = 2,
    ZHAR_VALUE_BOOL = 3,
    ZHAR_VALUE_STRING = 4,
    ZHAR_VALUE_ARRAY = 5,
    ZHAR_VALUE_MAP = 6,
    ZHAR_VALUE_FUNCTION = 7,
    ZHAR_VALUE_OBJECT = 8
} ZharValueType;
*/
import "C"
import (
	"encoding/json"
	"fmt"
	"unsafe"
	"github.com/zhar-lang/zhar/core/native/go/core_go/embed"
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
	"github.com/zhar-lang/zhar/core/native/go/core_go/runtime"
)

//export zhar_go_eval_ir
func zhar_go_eval_ir(buffer *C.uint8_t, length C.size_t) *C.ZharResult {
	result := (*C.ZharResult)(C.malloc(C.size_t(unsafe.Sizeof(C.ZharResult{}))))
	result.success = 0
	result.result = nil
	
	// Convert C buffer to Go slice
	data := C.GoBytes(unsafe.Pointer(buffer), C.int(length))
	
	// Deserialize IR module
	module, err := ir.DeserializeModule(data)
	if err != nil {
		result.success = 1
		errorMsg := fmt.Sprintf("Failed to deserialize IR: %v", err)
		result.error_message.data = C.CString(errorMsg)
		result.error_message.length = C.size_t(len(errorMsg))
		return result
	}
	
	// Execute
	engine := embed.NewEngine()
	value, err := engine.EvalIR(module)
	if err != nil {
		result.success = 1
		errorMsg := fmt.Sprintf("Execution failed: %v", err)
		result.error_message.data = C.CString(errorMsg)
		result.error_message.length = C.size_t(len(errorMsg))
		return result
	}
	
	// Convert result to C value
	cValue := valueToC(value)
	result.result = unsafe.Pointer(cValue)
	result.success = 0
	
	return result
}

//export zhar_go_eval_source
func zhar_go_eval_source(source *C.char) *C.ZharResult {
	result := (*C.ZharResult)(C.malloc(C.size_t(unsafe.Sizeof(C.ZharResult{}))))
	result.success = 1
	
	// Eval source is not yet implemented (requires parser)
	errorMsg := "Eval source not yet implemented - use EvalIR"
	result.error_message.data = C.CString(errorMsg)
	result.error_message.length = C.size_t(len(errorMsg))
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
		if result.result != nil {
			// Free the C value
			cValue := (*C.ZharValue)(result.result)
			freeCValue(cValue)
			C.free(unsafe.Pointer(cValue))
		}
		C.free(unsafe.Pointer(result))
	}
}

//export zhar_go_free_value
func zhar_go_free_value(value *C.ZharValue) {
	if value != nil {
		freeCValue(value)
		C.free(unsafe.Pointer(value))
	}
}

// valueToC converts a Go Value to C ZharValue
func valueToC(v runtime.Value) *C.ZharValue {
	cValue := (*C.ZharValue)(C.malloc(C.size_t(unsafe.Sizeof(C.ZharValue{}))))
	
	switch v.Type {
	case runtime.ValueNone:
		cValue.type_ = C.ZHAR_VALUE_NONE
		
	case runtime.ValueInt:
		cValue.type_ = C.ZHAR_VALUE_INT
		cValue.data.int_value = C.int64_t(v.Int)
		
	case runtime.ValueFloat:
		cValue.type_ = C.ZHAR_VALUE_FLOAT
		cValue.data.float_value = C.double(v.Float)
		
	case runtime.ValueBool:
		cValue.type_ = C.ZHAR_VALUE_BOOL
		if v.Bool {
			cValue.data.bool_value = 1
		} else {
			cValue.data.bool_value = 0
		}
		
	case runtime.ValueString:
		cValue.type_ = C.ZHAR_VALUE_STRING
		cStr := C.CString(v.Str)
		cValue.data.string_value.data = (*C.uint8_t)(unsafe.Pointer(cStr))
		cValue.data.string_value.length = C.size_t(len(v.Str))
		
	case runtime.ValueArray:
		// Arrays are more complex - would need to serialize
		cValue.type_ = C.ZHAR_VALUE_ARRAY
		// For now, set to nil
		cValue.data.array_value = nil
		
	case runtime.ValueMap:
		// Maps are more complex - would need to serialize
		cValue.type_ = C.ZHAR_VALUE_MAP
		// For now, set to nil
		cValue.data.map_value = nil
		
	default:
		cValue.type_ = C.ZHAR_VALUE_NONE
	}
	
	return cValue
}

// freeCValue frees resources in a C value
func freeCValue(value *C.ZharValue) {
	if value == nil {
		return
	}
	
	if value.type_ == C.ZHAR_VALUE_STRING {
		if value.data.string_value.data != nil {
			C.free(unsafe.Pointer(value.data.string_value.data))
		}
	}
	// Arrays and maps would need special handling if implemented
}

// CValueToGo converts a C ZharValue to Go Value
func CValueToGo(cValue *C.ZharValue) runtime.Value {
	if cValue == nil {
		return runtime.NewNone()
	}
	
	switch cValue.type_ {
	case C.ZHAR_VALUE_NONE:
		return runtime.NewNone()
		
	case C.ZHAR_VALUE_INT:
		return runtime.NewInt(int64(cValue.data.int_value))
		
	case C.ZHAR_VALUE_FLOAT:
		return runtime.NewFloat(float64(cValue.data.float_value))
		
	case C.ZHAR_VALUE_BOOL:
		return runtime.NewBool(cValue.data.bool_value != 0)
		
	case C.ZHAR_VALUE_STRING:
		if cValue.data.string_value.data != nil {
			str := C.GoStringN((*C.char)(unsafe.Pointer(cValue.data.string_value.data)), 
				C.int(cValue.data.string_value.length))
			return runtime.NewString(str)
		}
		return runtime.NewString("")
		
	default:
		return runtime.NewNone()
	}
}

// SerializeIRToBuffer serializes an IR module to a C buffer
func SerializeIRToBuffer(module *ir.Module) (*C.uint8_t, C.size_t, error) {
	data, err := ir.SerializeModule(module)
	if err != nil {
		return nil, 0, err
	}
	
	// Allocate C buffer
	cBuffer := (*C.uint8_t)(C.malloc(C.size_t(len(data))))
	C.memcpy(unsafe.Pointer(cBuffer), unsafe.Pointer(&data[0]), C.size_t(len(data)))
	
	return cBuffer, C.size_t(len(data)), nil
}

// DeserializeIRFromBuffer deserializes an IR module from a C buffer
func DeserializeIRFromBuffer(buffer *C.uint8_t, length C.size_t) (*ir.Module, error) {
	data := C.GoBytes(unsafe.Pointer(buffer), C.int(length))
	return ir.DeserializeModule(data)
}

