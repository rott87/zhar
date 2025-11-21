package vm

import (
	"fmt"
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
	"github.com/zhar-lang/zhar/core/native/go/core_go/runtime"
)

// Note: Extended handlers are in executor_extended.go

// InstructionExecutor handles instruction execution with jump table for performance
type InstructionExecutor struct {
	handlers map[ir.Opcode]func(*VM, ir.Instruction, ir.Function) error
}

// NewInstructionExecutor creates a new instruction executor with jump table
func NewInstructionExecutor() *InstructionExecutor {
	exec := &InstructionExecutor{
		handlers: make(map[ir.Opcode]func(*VM, ir.Instruction, ir.Function) error),
	}
	
	// Register all handlers
	exec.registerHandlers()
	return exec
}

// registerHandlers registers all instruction handlers
func (ie *InstructionExecutor) registerHandlers() {
	ie.handlers[ir.OpNop] = ie.handleNop
	ie.handlers[ir.OpHalt] = ie.handleHalt
	ie.handlers[ir.OpLoadConst] = ie.handleLoadConst
	ie.handlers[ir.OpPush] = ie.handlePush
	ie.handlers[ir.OpPop] = ie.handlePop
	ie.handlers[ir.OpAdd] = ie.handleAdd
	ie.handlers[ir.OpSub] = ie.handleSub
	ie.handlers[ir.OpMul] = ie.handleMul
	ie.handlers[ir.OpDiv] = ie.handleDiv
	ie.handlers[ir.OpMod] = ie.handleMod
	ie.handlers[ir.OpPow] = ie.handlePow
	ie.handlers[ir.OpEq] = ie.handleEq
	ie.handlers[ir.OpNe] = ie.handleNe
	ie.handlers[ir.OpLt] = ie.handleLt
	ie.handlers[ir.OpLe] = ie.handleLe
	ie.handlers[ir.OpGt] = ie.handleGt
	ie.handlers[ir.OpGe] = ie.handleGe
	ie.handlers[ir.OpAnd] = ie.handleAnd
	ie.handlers[ir.OpOr] = ie.handleOr
	ie.handlers[ir.OpNot] = ie.handleNot
	ie.handlers[ir.OpJump] = ie.handleJump
	ie.handlers[ir.OpJumpIfFalse] = ie.handleJumpIfFalse
	ie.handlers[ir.OpJumpIfTrue] = ie.handleJumpIfTrue
	ie.handlers[ir.OpCall] = ie.handleCall
	ie.handlers[ir.OpReturn] = ie.handleReturn
	ie.handlers[ir.OpLoad] = ie.handleLoad
	ie.handlers[ir.OpStore] = ie.handleStore
	ie.handlers[ir.OpLoadGlobal] = ie.handleLoadGlobal
	ie.handlers[ir.OpStoreGlobal] = ie.handleStoreGlobal
	ie.handlers[ir.OpLoadArray] = ie.handleLoadArray
	ie.handlers[ir.OpStoreArray] = ie.handleStoreArray
	ie.handlers[ir.OpLoadMap] = ie.handleLoadMap
	ie.handlers[ir.OpStoreMap] = ie.handleStoreMap
	ie.handlers[ir.OpLoadString] = ie.handleLoadString
	ie.handlers[ir.OpBuiltin] = ie.handleBuiltin
}

// Execute executes an instruction using the jump table
func (ie *InstructionExecutor) Execute(vm *VM, instr ir.Instruction, fn ir.Function) error {
	handler, ok := ie.handlers[instr.Opcode]
	if !ok {
		return fmt.Errorf("unimplemented opcode: %s", instr.Opcode)
	}
	return handler(vm, instr, fn)
}

// Handler implementations
func (ie *InstructionExecutor) handleNop(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return nil
}

func (ie *InstructionExecutor) handleHalt(vm *VM, instr ir.Instruction, fn ir.Function) error {
	vm.pc = uint32(len(fn.Instructions))
	return nil
}

func (ie *InstructionExecutor) handleLoadConst(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Use function constants if available, otherwise module constants
	constants := vm.currentFuncConstants
	if constants == nil || len(constants) == 0 {
		constants = vm.constants
	}
	
	if int(instr.Arg1) >= len(constants) {
		return fmt.Errorf("constant index out of bounds: %d (have %d)", instr.Arg1, len(constants))
	}
	constVal := constants[instr.Arg1]
	vm.stack.Push(vm.constantToValue(constVal))
	return nil
}

func (ie *InstructionExecutor) handlePush(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Push is typically handled by other instructions
	return nil
}

func (ie *InstructionExecutor) handlePop(vm *VM, instr ir.Instruction, fn ir.Function) error {
	vm.stack.Pop()
	return nil
}

func (ie *InstructionExecutor) handleAdd(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		if a.Type == runtime.ValueInt && b.Type == runtime.ValueInt {
			return runtime.NewInt(a.Int + b.Int)
		}
		af := vm.valueToFloat(a)
		bf := vm.valueToFloat(b)
		return runtime.NewFloat(af + bf)
	})
}

func (ie *InstructionExecutor) handleSub(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		if a.Type == runtime.ValueInt && b.Type == runtime.ValueInt {
			return runtime.NewInt(a.Int - b.Int)
		}
		af := vm.valueToFloat(a)
		bf := vm.valueToFloat(b)
		return runtime.NewFloat(af - bf)
	})
}

func (ie *InstructionExecutor) handleMul(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		if a.Type == runtime.ValueInt && b.Type == runtime.ValueInt {
			return runtime.NewInt(a.Int * b.Int)
		}
		af := vm.valueToFloat(a)
		bf := vm.valueToFloat(b)
		return runtime.NewFloat(af * bf)
	})
}

func (ie *InstructionExecutor) handleDiv(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		af := vm.valueToFloat(a)
		bf := vm.valueToFloat(b)
		if bf == 0 {
			return runtime.NewNone()
		}
		return runtime.NewFloat(af / bf)
	})
}

func (ie *InstructionExecutor) handleMod(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		if a.Type == runtime.ValueInt && b.Type == runtime.ValueInt {
			if b.Int == 0 {
				return runtime.NewNone()
			}
			return runtime.NewInt(a.Int % b.Int)
		}
		return runtime.NewNone()
	})
}

func (ie *InstructionExecutor) handlePow(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Not implemented yet - would require math.Pow
	return fmt.Errorf("pow not yet implemented")
}

func (ie *InstructionExecutor) handleEq(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		return runtime.NewBool(a.Equal(b))
	})
}

func (ie *InstructionExecutor) handleNe(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		return runtime.NewBool(!a.Equal(b))
	})
}

func (ie *InstructionExecutor) handleLt(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		af := vm.valueToFloat(a)
		bf := vm.valueToFloat(b)
		return runtime.NewBool(af < bf)
	})
}

func (ie *InstructionExecutor) handleLe(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		af := vm.valueToFloat(a)
		bf := vm.valueToFloat(b)
		return runtime.NewBool(af <= bf)
	})
}

func (ie *InstructionExecutor) handleGt(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		af := vm.valueToFloat(a)
		bf := vm.valueToFloat(b)
		return runtime.NewBool(af > bf)
	})
}

func (ie *InstructionExecutor) handleGe(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		af := vm.valueToFloat(a)
		bf := vm.valueToFloat(b)
		return runtime.NewBool(af >= bf)
	})
}

func (ie *InstructionExecutor) handleAnd(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		return runtime.NewBool(a.IsTruthy() && b.IsTruthy())
	})
}

func (ie *InstructionExecutor) handleOr(vm *VM, instr ir.Instruction, fn ir.Function) error {
	return vm.executeBinaryOp(func(a, b runtime.Value) runtime.Value {
		return runtime.NewBool(a.IsTruthy() || b.IsTruthy())
	})
}

func (ie *InstructionExecutor) handleNot(vm *VM, instr ir.Instruction, fn ir.Function) error {
	if vm.stack.Size() < 1 {
		return fmt.Errorf("stack underflow")
	}
	val := vm.stack.Pop()
	vm.stack.Push(runtime.NewBool(!val.IsTruthy()))
	return nil
}

func (ie *InstructionExecutor) handleJump(vm *VM, instr ir.Instruction, fn ir.Function) error {
	vm.pc = instr.Arg1 - 1
	return nil
}

func (ie *InstructionExecutor) handleJumpIfFalse(vm *VM, instr ir.Instruction, fn ir.Function) error {
	val := vm.stack.Pop()
	if !val.IsTruthy() {
		vm.pc = instr.Arg1 - 1
	}
	return nil
}

func (ie *InstructionExecutor) handleJumpIfTrue(vm *VM, instr ir.Instruction, fn ir.Function) error {
	val := vm.stack.Pop()
	if val.IsTruthy() {
		vm.pc = instr.Arg1 - 1
	}
	return nil
}

func (ie *InstructionExecutor) handleCall(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Get function index from argument
	funcIndex := int(instr.Arg1)
	
	// Get arguments from stack
	argCount := int(instr.Arg2)
	if vm.stack.Size() < argCount {
		return fmt.Errorf("not enough arguments on stack")
	}
	
	args := make([]runtime.Value, argCount)
	for i := argCount - 1; i >= 0; i-- {
		args[i] = vm.stack.Pop()
	}
	
	// Call function
	return vm.CallFunction(funcIndex, args)
}

func (ie *InstructionExecutor) handleReturn(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Return value is already on stack
	// Frame will be popped by executeFunction
	return nil
}

func (ie *InstructionExecutor) handleLoad(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Load local variable
	if len(vm.frames) == 0 {
		return fmt.Errorf("no active frame")
	}
	frame := vm.frames[len(vm.frames)-1]
	localIndex := int(instr.Arg1)
	if localIndex >= len(frame.Locals) {
		return fmt.Errorf("local index out of bounds: %d", localIndex)
	}
	vm.stack.Push(frame.Locals[localIndex])
	return nil
}

func (ie *InstructionExecutor) handleStore(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Store to local variable
	if len(vm.frames) == 0 {
		return fmt.Errorf("no active frame")
	}
	frame := vm.frames[len(vm.frames)-1]
	localIndex := int(instr.Arg1)
	if localIndex >= len(frame.Locals) {
		return fmt.Errorf("local index out of bounds: %d", localIndex)
	}
	if vm.stack.Size() < 1 {
		return fmt.Errorf("stack underflow")
	}
	frame.Locals[localIndex] = vm.stack.Pop()
	return nil
}

func (ie *InstructionExecutor) handleLoadGlobal(vm *VM, instr ir.Instruction, fn ir.Function) error {
	globalIndex := int(instr.Arg1)
	if globalIndex >= len(vm.globals) {
		return fmt.Errorf("global index out of bounds: %d", globalIndex)
	}
	vm.stack.Push(vm.globals[globalIndex])
	return nil
}

func (ie *InstructionExecutor) handleStoreGlobal(vm *VM, instr ir.Instruction, fn ir.Function) error {
	globalIndex := int(instr.Arg1)
	if globalIndex >= len(vm.globals) {
		return fmt.Errorf("global index out of bounds: %d", globalIndex)
	}
	if vm.stack.Size() < 1 {
		return fmt.Errorf("stack underflow")
	}
	vm.globals[globalIndex] = vm.stack.Pop()
	return nil
}

