/**
 * ЖАР C++ Core v3 - Go Bindings
 * 
 * Safe wrapper над C ABI чрез cgo
 */

package zhar

/*
#cgo CFLAGS: -I../../v3/include
#cgo LDFLAGS: -L../../build-debug -lzhar_core_v3
#include "ffi/c_abi_v3.h"
*/
import "C"
import (
	"errors"
	"fmt"
	"unsafe"
)

// Compiler represents a v3 compiler instance
type Compiler struct {
	handle C.ZharV3CompilerHandle
}

// NewCompiler creates a new v3 compiler instance
func NewCompiler() (*Compiler, error) {
	handle := C.zhar_v3_compiler_create()
	if handle == nil {
		return nil, errors.New("failed to create compiler")
	}
	return &Compiler{handle: handle}, nil
}

// Close releases the compiler resources
func (c *Compiler) Close() {
	if c.handle != nil {
		C.zhar_v3_compiler_destroy(c.handle)
		c.handle = nil
	}
}

// ZirProgram represents a compiled ZIR program
type ZirProgram struct {
	handle C.ZharV3ZirProgramHandle
}

// CompileError represents a compilation error
type CompileError struct {
	Code    uint32
	Message string
	Span    *Span
}

func (e *CompileError) Error() string {
	if e.Span != nil {
		return fmt.Sprintf("Error %d: %s at %d:%d", e.Code, e.Message, e.Span.StartLine, e.Span.StartCol)
	}
	return fmt.Sprintf("Error %d: %s", e.Code, e.Message)
}

// Span represents a source code location
type Span struct {
	StartLine uint32
	StartCol  uint32
	EndLine   uint32
	EndCol    uint32
}

// Compile compiles source code to ZIR
func (c *Compiler) Compile(source string) (*ZirProgram, error) {
	cSource := C.CString(source)
	defer C.free(unsafe.Pointer(cSource))

	resultHandle := C.zhar_v3_compile_to_zir(c.handle, cSource)
	if resultHandle == nil {
		return nil, errors.New("compilation failed")
	}
	defer C.zhar_v3_result_destroy(resultHandle)

	result := C.zhar_v3_result_get(resultHandle)
	if result.success != 0 {
		return &ZirProgram{handle: result.zir_program}, nil
	}

	// Error case
	error := result.error
	message := C.GoString(error.message)
	span := &Span{
		StartLine: uint32(error.start_line),
		StartCol:  uint32(error.start_col),
		EndLine:   uint32(error.end_line),
		EndCol:    uint32(error.end_col),
	}

	return nil, &CompileError{
		Code:    uint32(error.code),
		Message: message,
		Span:    span,
	}
}

// Execute executes the ZIR program
func (p *ZirProgram) Execute() error {
	result := C.zhar_v3_zir_execute(p.handle)
	if result != 0 {
		return errors.New("execution failed")
	}
	return nil
}

// Close releases the ZIR program resources
func (p *ZirProgram) Close() {
	if p.handle != nil {
		C.zhar_v3_zir_program_destroy(p.handle)
		p.handle = nil
	}
}

// Version returns the v3 core version
func Version() string {
	return C.GoString(C.zhar_v3_version())
}


