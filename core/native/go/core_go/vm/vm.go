// Package vm provides the virtual machine for executing ЖАР code
package vm

import (
	"fmt"
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
	"github.com/zhar-lang/zhar/core/native/go/core_go/runtime"
)

// VM represents the ЖАР virtual machine
// Optimized for performance with concrete types and minimal allocations
type VM struct {
	module      *ir.Module
	stack       *Stack
	frames      []*runtime.StackFrame
	globals     []runtime.Value
	constants   []ir.Constant
	memoryPool  *runtime.MemoryPool
	executor    *InstructionExecutor
	currentFuncConstants []ir.Constant // Current function's constants
	pc          uint32 // Program counter
	currentFunc int    // Current function index
}

// NewVM creates a new VM instance
func NewVM(module *ir.Module) *VM {
	// Pre-allocate stack with reasonable capacity
	stackCapacity := 256
	if len(module.Functions) > 0 {
		// Estimate based on largest function
		maxInstr := 0
		for _, fn := range module.Functions {
			if len(fn.Instructions) > maxInstr {
				maxInstr = len(fn.Instructions)
			}
		}
		stackCapacity = maxInstr * 2 // Conservative estimate
	}

	return &VM{
		module:     module,
		stack:      NewStack(stackCapacity),
		frames:     make([]*runtime.StackFrame, 0, 8), // Pre-allocate frame stack
		globals:    make([]runtime.Value, len(module.Globals)),
		constants:  module.Constants,
		memoryPool: runtime.NewMemoryPool(),
		executor:   NewInstructionExecutor(),
		pc:         0,
		currentFunc: -1,
	}
}

// Execute executes the VM
func (vm *VM) Execute() error {
	if len(vm.module.Functions) == 0 {
		return fmt.Errorf("module has no functions")
	}

	// Find main function
	mainIdx := -1
	for i, fn := range vm.module.Functions {
		if fn.Name == "main" || fn.Name == "" {
			mainIdx = i
			break
		}
	}

	if mainIdx < 0 {
		return fmt.Errorf("no main function found")
	}

	return vm.CallFunction(mainIdx, nil)
}

// CallFunction calls a function by index
func (vm *VM) CallFunction(funcIndex int, args []runtime.Value) error {
	if funcIndex < 0 || funcIndex >= len(vm.module.Functions) {
		return fmt.Errorf("invalid function index: %d", funcIndex)
	}

	fn := vm.module.Functions[funcIndex]

	// Create new frame
	frame := vm.memoryPool.GetFrame()
	frame.FunctionIndex = uint32(funcIndex)
	frame.ReturnAddress = vm.pc
	frame.StackBase = vm.stack.Size()
	frame.Locals = make([]runtime.Value, fn.Locals)

	// Copy arguments to locals
	for i := 0; i < len(args) && i < int(fn.Arity); i++ {
		frame.Locals[i] = args[i]
	}

	// Push frame
	vm.frames = append(vm.frames, frame)
	vm.currentFunc = funcIndex
	vm.pc = 0

	// Execute function
	return vm.executeFunction(funcIndex)
}

// executeFunction executes a function's instructions
func (vm *VM) executeFunction(funcIndex int) error {
	fn := vm.module.Functions[funcIndex]
	instructions := fn.Instructions
	
	// Store function constants for access during execution
	vm.currentFuncConstants = fn.Constants

	for vm.pc < uint32(len(instructions)) {
		instr := instructions[vm.pc]

		if err := vm.executor.Execute(vm, instr, fn); err != nil {
			return fmt.Errorf("error at PC %d (line %d): %w", vm.pc, instr.Line, err)
		}

		vm.pc++
	}
	
	vm.currentFuncConstants = nil

	// Pop frame
	if len(vm.frames) > 0 {
		lastFrame := vm.frames[len(vm.frames)-1]
		vm.memoryPool.PutFrame(lastFrame)
		vm.frames = vm.frames[:len(vm.frames)-1]
		if len(vm.frames) > 0 {
			vm.currentFunc = int(vm.frames[len(vm.frames)-1].FunctionIndex)
			vm.pc = vm.frames[len(vm.frames)-1].ReturnAddress
		}
	}

	return nil
}

// executeInstruction is now handled by InstructionExecutor
// Kept for backward compatibility if needed

// executeBinaryOp executes a binary operation
func (vm *VM) executeBinaryOp(op func(a, b runtime.Value) runtime.Value) error {
	if vm.stack.Size() < 2 {
		return fmt.Errorf("stack underflow")
	}
	b := vm.stack.Pop()
	a := vm.stack.Pop()
	result := op(a, b)
	vm.stack.Push(result)
	return nil
}

// constantToValue converts an IR constant to a runtime Value
func (vm *VM) constantToValue(c ir.Constant) runtime.Value {
	switch c.Type {
	case ir.TypeInt:
		if v, ok := c.Value.(int64); ok {
			return runtime.NewInt(v)
		}
	case ir.TypeFloat:
		if v, ok := c.Value.(float64); ok {
			return runtime.NewFloat(v)
		}
	case ir.TypeBool:
		if v, ok := c.Value.(bool); ok {
			return runtime.NewBool(v)
		}
	case ir.TypeString:
		if v, ok := c.Value.(string); ok {
			return runtime.NewString(v)
		}
	}
	return runtime.NewNone()
}

// valueToFloat converts a Value to float64
func (vm *VM) valueToFloat(v runtime.Value) float64 {
	switch v.Type {
	case runtime.ValueInt:
		return float64(v.Int)
	case runtime.ValueFloat:
		return v.Float
	default:
		return 0.0
	}
}

// GetStack returns the current stack (for debugging)
func (vm *VM) GetStack() *Stack {
	return vm.stack
}

