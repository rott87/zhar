package integration

import (
	"testing"
	"github.com/zhar-lang/zhar/core/native/go/core_go/embed"
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
)

func TestSimpleArithmetic(t *testing.T) {
	module := ir.NewModule("test")
	
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0}, // 10
			{Opcode: ir.OpLoadConst, Arg1: 1}, // 20
			{Opcode: ir.OpAdd},                 // 30
			{Opcode: ir.OpLoadConst, Arg1: 2}, // 5
			{Opcode: ir.OpMul},                 // 150
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
			{Type: ir.TypeInt, Value: int64(20)},
			{Type: ir.TypeInt, Value: int64(5)},
		},
	}
	module.AddFunction(fn)
	
	engine := embed.NewEngine()
	result, err := engine.EvalIR(module)
	if err != nil {
		t.Fatalf("Execution failed: %v", err)
	}
	
	val, err := result.Int()
	if err != nil {
		t.Fatalf("Failed to get int value: %v", err)
	}
	
	if val != 150 {
		t.Errorf("Expected 150, got %d", val)
	}
}

func TestConditionalExecution(t *testing.T) {
	module := ir.NewModule("test")
	
	// if (10 > 5) return 100 else return 200
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0}, // 10
			{Opcode: ir.OpLoadConst, Arg1: 1}, // 5
			{Opcode: ir.OpGt},                 // 10 > 5 = true
			{Opcode: ir.OpJumpIfFalse, Arg1: 6}, // Jump to else if false
			{Opcode: ir.OpLoadConst, Arg1: 2}, // 100
			{Opcode: ir.OpJump, Arg1: 7},      // Jump to end
			// else:
			{Opcode: ir.OpLoadConst, Arg1: 3}, // 200
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
			{Type: ir.TypeInt, Value: int64(5)},
			{Type: ir.TypeInt, Value: int64(100)},
			{Type: ir.TypeInt, Value: int64(200)},
		},
	}
	module.AddFunction(fn)
	
	engine := embed.NewEngine()
	result, err := engine.EvalIR(module)
	if err != nil {
		t.Fatalf("Execution failed: %v", err)
	}
	
	val, err := result.Int()
	if err != nil {
		t.Fatalf("Failed to get int value: %v", err)
	}
	
	if val != 100 {
		t.Errorf("Expected 100, got %d", val)
	}
}

func TestFunctionCall(t *testing.T) {
	module := ir.NewModule("test")
	
	// Function that adds 10 to its argument
	add10 := ir.Function{
		Name: "add10",
		Arity: 1,
		Locals: 1,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoad, Arg1: 0},      // Load arg0
			{Opcode: ir.OpLoadConst, Arg1: 0}, // Load 10
			{Opcode: ir.OpAdd},                 // Add
			{Opcode: ir.OpReturn},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
		},
	}
	
	// Main function that calls add10(5)
	main := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 1}, // Load 5
			{Opcode: ir.OpCall, Arg1: 0, Arg2: 1}, // Call add10 with 1 arg
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
			{Type: ir.TypeInt, Value: int64(5)},
		},
	}
	
	module.AddFunction(add10)
	module.AddFunction(main)
	
	engine := embed.NewEngine()
	result, err := engine.EvalIR(module)
	if err != nil {
		t.Fatalf("Execution failed: %v", err)
	}
	
	val, err := result.Int()
	if err != nil {
		t.Fatalf("Failed to get int value: %v", err)
	}
	
	if val != 15 {
		t.Errorf("Expected 15, got %d", val)
	}
}

func TestIRSerializationRoundTrip(t *testing.T) {
	// Create module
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
	
	// Serialize
	data, err := ir.SerializeModule(module)
	if err != nil {
		t.Fatalf("Failed to serialize: %v", err)
	}
	
	// Deserialize
	deserialized, err := ir.DeserializeModule(data)
	if err != nil {
		t.Fatalf("Failed to deserialize: %v", err)
	}
	
	// Execute deserialized module
	engine := embed.NewEngine()
	result, err := engine.EvalIR(deserialized)
	if err != nil {
		t.Fatalf("Execution failed: %v", err)
	}
	
	val, err := result.Int()
	if err != nil {
		t.Fatalf("Failed to get int value: %v", err)
	}
	
	if val != 42 {
		t.Errorf("Expected 42, got %d", val)
	}
}

