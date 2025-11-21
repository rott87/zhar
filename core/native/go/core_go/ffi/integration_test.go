package ffi

import (
	"testing"
	"unsafe"
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
	"C"
)

func TestCABISerialization(t *testing.T) {
	module := ir.NewModule("test")
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0},
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(42)},
		},
	}
	module.AddFunction(fn)
	
	// Serialize to buffer
	buffer, length, err := SerializeIRToBuffer(module)
	if err != nil {
		t.Fatalf("Failed to serialize: %v", err)
	}
	defer C.free(unsafe.Pointer(buffer))
	
	if length == 0 {
		t.Error("Expected non-zero buffer length")
	}
	
	// Deserialize from buffer
	deserialized, err := DeserializeIRFromBuffer(buffer, length)
	if err != nil {
		t.Fatalf("Failed to deserialize: %v", err)
	}
	
	if deserialized.Name != module.Name {
		t.Errorf("Expected name %s, got %s", module.Name, deserialized.Name)
	}
}

func TestIRSpecConversion(t *testing.T) {
	module := ir.NewModule("test")
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0},
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(100)},
		},
	}
	module.AddFunction(fn)
	
	// Convert to spec
	spec := module.ToSpec()
	if spec == nil {
		t.Fatal("Expected non-nil spec")
	}
	
	if spec.Version != ir.IRFormatVersion {
		t.Errorf("Expected version %s, got %s", ir.IRFormatVersion, spec.Version)
	}
	
	if spec.Module.Name != module.Name {
		t.Errorf("Expected module name %s, got %s", module.Name, spec.Module.Name)
	}
	
	// Convert back from spec
	converted, err := ir.FromSpec(spec)
	if err != nil {
		t.Fatalf("Failed to convert from spec: %v", err)
	}
	
	if converted.Name != module.Name {
		t.Errorf("Expected name %s, got %s", module.Name, converted.Name)
	}
	
	if len(converted.Functions) != 1 {
		t.Fatalf("Expected 1 function, got %d", len(converted.Functions))
	}
}

func TestRustBridge(t *testing.T) {
	bridge := NewRustBridge()
	if bridge == nil {
		t.Fatal("Expected non-nil bridge")
	}
	
	module := ir.NewModule("test")
	data, err := bridge.ConvertIR(module)
	if err != nil {
		t.Fatalf("Failed to convert IR: %v", err)
	}
	
	if len(data) == 0 {
		t.Error("Expected non-empty IR data")
	}
}

func TestCppBridge(t *testing.T) {
	bridge := NewCppBridge()
	if bridge == nil {
		t.Fatal("Expected non-nil bridge")
	}
	
	module := ir.NewModule("test")
	data, err := bridge.ConvertIR(module)
	if err != nil {
		t.Fatalf("Failed to convert IR: %v", err)
	}
	
	if len(data) == 0 {
		t.Error("Expected non-empty IR data")
	}
}

