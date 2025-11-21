package vm

import (
	"testing"
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
	"github.com/zhar-lang/zhar/core/native/go/core_go/runtime"
)

func TestStackBasic(t *testing.T) {
	stack := NewStack(64)
	
	// Test push and pop
	stack.Push(runtime.NewInt(42))
	stack.Push(runtime.NewFloat(3.14))
	stack.Push(runtime.NewBool(true))
	
	if stack.Size() != 3 {
		t.Errorf("Expected stack size 3, got %d", stack.Size())
	}
	
	// Test pop
	val := stack.Pop()
	if val.Type != runtime.ValueBool || !val.Bool {
		t.Errorf("Expected bool true, got %v", val)
	}
	
	val = stack.Pop()
	if val.Type != runtime.ValueFloat || val.Float != 3.14 {
		t.Errorf("Expected float 3.14, got %v", val)
	}
	
	val = stack.Pop()
	if val.Type != runtime.ValueInt || val.Int != 42 {
		t.Errorf("Expected int 42, got %v", val)
	}
	
	if stack.Size() != 0 {
		t.Errorf("Expected empty stack, got size %d", stack.Size())
	}
}

func TestStackPeek(t *testing.T) {
	stack := NewStack(64)
	
	stack.Push(runtime.NewInt(10))
	stack.Push(runtime.NewInt(20))
	
	// Peek should not remove
	val := stack.Peek()
	if val.Int != 20 {
		t.Errorf("Expected 20, got %d", val.Int)
	}
	
	if stack.Size() != 2 {
		t.Errorf("Expected size 2, got %d", stack.Size())
	}
}

func TestVMArithmetic(t *testing.T) {
	module := ir.NewModule("test")
	
	// Create a simple function: return 10 + 20
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0}, // Load 10
			{Opcode: ir.OpLoadConst, Arg1: 1}, // Load 20
			{Opcode: ir.OpAdd},                 // Add
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
			{Type: ir.TypeInt, Value: int64(20)},
		},
	}
	module.AddFunction(fn)
	
	vm := NewVM(module)
	err := vm.Execute()
	if err != nil {
		t.Fatalf("Execution failed: %v", err)
	}
	
	// Check result on stack
	stack := vm.GetStack()
	if stack.Size() != 1 {
		t.Fatalf("Expected 1 value on stack, got %d", stack.Size())
	}
	
	result := stack.Peek()
	if result.Type != runtime.ValueInt || result.Int != 30 {
		t.Errorf("Expected 30, got %v", result)
	}
}

func TestVMSubtraction(t *testing.T) {
	module := ir.NewModule("test")
	
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0}, // Load 50
			{Opcode: ir.OpLoadConst, Arg1: 1}, // Load 20
			{Opcode: ir.OpSub},                 // Subtract
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(50)},
			{Type: ir.TypeInt, Value: int64(20)},
		},
	}
	module.AddFunction(fn)
	
	vm := NewVM(module)
	err := vm.Execute()
	if err != nil {
		t.Fatalf("Execution failed: %v", err)
	}
	
	result := vm.GetStack().Peek()
	if result.Int != 30 {
		t.Errorf("Expected 30, got %d", result.Int)
	}
}

func TestVMMultiplication(t *testing.T) {
	module := ir.NewModule("test")
	
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0}, // Load 6
			{Opcode: ir.OpLoadConst, Arg1: 1}, // Load 7
			{Opcode: ir.OpMul},                 // Multiply
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(6)},
			{Type: ir.TypeInt, Value: int64(7)},
		},
	}
	module.AddFunction(fn)
	
	vm := NewVM(module)
	err := vm.Execute()
	if err != nil {
		t.Fatalf("Execution failed: %v", err)
	}
	
	result := vm.GetStack().Peek()
	if result.Int != 42 {
		t.Errorf("Expected 42, got %d", result.Int)
	}
}

func TestVMDivision(t *testing.T) {
	module := ir.NewModule("test")
	
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0}, // Load 100
			{Opcode: ir.OpLoadConst, Arg1: 1}, // Load 4
			{Opcode: ir.OpDiv},                 // Divide
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(100)},
			{Type: ir.TypeInt, Value: int64(4)},
		},
	}
	module.AddFunction(fn)
	
	vm := NewVM(module)
	err := vm.Execute()
	if err != nil {
		t.Fatalf("Execution failed: %v", err)
	}
	
	result := vm.GetStack().Peek()
	if result.Float != 25.0 {
		t.Errorf("Expected 25.0, got %f", result.Float)
	}
}

