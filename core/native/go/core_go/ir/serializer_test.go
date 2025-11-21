package ir

import (
	"bytes"
	"testing"
)

func TestSerializeDeserializeModule(t *testing.T) {
	// Create a test module
	module := NewModule("test")
	
	fn := Function{
		Name: "main",
		Arity: 0,
		Instructions: []Instruction{
			{Opcode: OpLoadConst, Arg1: 0},
			{Opcode: OpAdd},
			{Opcode: OpHalt},
		},
		Constants: []Constant{
			{Type: TypeInt, Value: int64(42)},
		},
	}
	module.AddFunction(fn)
	
	// Serialize
	data, err := SerializeModule(module)
	if err != nil {
		t.Fatalf("Failed to serialize: %v", err)
	}
	
	// Deserialize
	deserialized, err := DeserializeModule(data)
	if err != nil {
		t.Fatalf("Failed to deserialize: %v", err)
	}
	
	// Verify
	if deserialized.Name != module.Name {
		t.Errorf("Expected name %s, got %s", module.Name, deserialized.Name)
	}
	
	if len(deserialized.Functions) != 1 {
		t.Fatalf("Expected 1 function, got %d", len(deserialized.Functions))
	}
	
	deserializedFn := deserialized.Functions[0]
	if deserializedFn.Name != fn.Name {
		t.Errorf("Expected function name %s, got %s", fn.Name, deserializedFn.Name)
	}
	
	if len(deserializedFn.Instructions) != len(fn.Instructions) {
		t.Errorf("Expected %d instructions, got %d", len(fn.Instructions), len(deserializedFn.Instructions))
	}
}

func TestWriteReadModule(t *testing.T) {
	module := NewModule("test")
	fn := Function{
		Name: "main",
		Arity: 0,
		Instructions: []Instruction{
			{Opcode: OpLoadConst, Arg1: 0},
			{Opcode: OpHalt},
		},
		Constants: []Constant{
			{Type: TypeInt, Value: int64(100)},
		},
	}
	module.AddFunction(fn)
	
	// Write to buffer
	var buf bytes.Buffer
	err := WriteModule(&buf, module)
	if err != nil {
		t.Fatalf("Failed to write module: %v", err)
	}
	
	// Read from buffer
	readModule, err := ReadModule(&buf)
	if err != nil {
		t.Fatalf("Failed to read module: %v", err)
	}
	
	if readModule.Name != module.Name {
		t.Errorf("Expected name %s, got %s", module.Name, readModule.Name)
	}
}

