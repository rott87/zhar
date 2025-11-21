package vm

import (
	"testing"
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
	"github.com/zhar-lang/zhar/core/native/go/core_go/runtime"
)

func BenchmarkStackPushPop(b *testing.B) {
	stack := NewStack(1024)
	val := runtime.NewInt(42)
	
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		stack.Push(val)
		stack.Pop()
	}
}

func BenchmarkStackPush(b *testing.B) {
	stack := NewStack(1024)
	val := runtime.NewInt(42)
	
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		stack.Push(val)
	}
	b.StopTimer()
	stack.Clear()
}

func BenchmarkVMAdd(b *testing.B) {
	module := ir.NewModule("bench")
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0},
			{Opcode: ir.OpLoadConst, Arg1: 1},
			{Opcode: ir.OpAdd},
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
			{Type: ir.TypeInt, Value: int64(20)},
		},
	}
	module.AddFunction(fn)
	
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		vm := NewVM(module)
		vm.Execute()
	}
}

func BenchmarkVMArithmetic(b *testing.B) {
	module := ir.NewModule("bench")
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0}, // 10
			{Opcode: ir.OpLoadConst, Arg1: 1}, // 20
			{Opcode: ir.OpAdd},                 // 30
			{Opcode: ir.OpLoadConst, Arg1: 2}, // 5
			{Opcode: ir.OpMul},                 // 150
			{Opcode: ir.OpLoadConst, Arg1: 3}, // 3
			{Opcode: ir.OpDiv},                 // 50
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
			{Type: ir.TypeInt, Value: int64(20)},
			{Type: ir.TypeInt, Value: int64(5)},
			{Type: ir.TypeInt, Value: int64(3)},
		},
	}
	module.AddFunction(fn)
	
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		vm := NewVM(module)
		vm.Execute()
	}
}

func BenchmarkVMLoadConst(b *testing.B) {
	module := ir.NewModule("bench")
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: make([]ir.Instruction, 100),
		Constants:    make([]ir.Constant, 100),
	}
	
	for i := 0; i < 100; i++ {
		fn.Instructions[i] = ir.Instruction{
			Opcode: ir.OpLoadConst,
			Arg1:   uint32(i % 10),
		}
		fn.Constants[i] = ir.Constant{
			Type:  ir.TypeInt,
			Value: int64(i),
		}
	}
	fn.Instructions[99] = ir.Instruction{Opcode: ir.OpHalt}
	
	module.AddFunction(fn)
	
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		vm := NewVM(module)
		vm.Execute()
	}
}

