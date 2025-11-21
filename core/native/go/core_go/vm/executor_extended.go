package vm

import (
	"fmt"
	"math"
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
	"github.com/zhar-lang/zhar/core/native/go/core_go/runtime"
)

// Extended instruction handlers for arrays, maps, and strings

func (ie *InstructionExecutor) handleLoadArray(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Load array element
	if vm.stack.Size() < 2 {
		return fmt.Errorf("stack underflow")
	}
	indexVal := vm.stack.Pop()
	arrayVal := vm.stack.Pop()
	
	if arrayVal.Type != runtime.ValueArray || arrayVal.Array == nil {
		return fmt.Errorf("expected array, got %v", arrayVal.Type)
	}
	
	if indexVal.Type != runtime.ValueInt {
		return fmt.Errorf("expected integer index, got %v", indexVal.Type)
	}
	
	idx := int(indexVal.Int)
	arr := *arrayVal.Array
	
	if idx < 0 || idx >= len(arr) {
		return fmt.Errorf("array index out of bounds: %d", idx)
	}
	
	vm.stack.Push(arr[idx])
	return nil
}

func (ie *InstructionExecutor) handleStoreArray(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Store to array element
	if vm.stack.Size() < 3 {
		return fmt.Errorf("stack underflow")
	}
	value := vm.stack.Pop()
	indexVal := vm.stack.Pop()
	arrayVal := vm.stack.Pop()
	
	if arrayVal.Type != runtime.ValueArray || arrayVal.Array == nil {
		return fmt.Errorf("expected array, got %v", arrayVal.Type)
	}
	
	if indexVal.Type != runtime.ValueInt {
		return fmt.Errorf("expected integer index, got %v", indexVal.Type)
	}
	
	idx := int(indexVal.Int)
	arr := *arrayVal.Array
	
	if idx < 0 || idx >= len(arr) {
		return fmt.Errorf("array index out of bounds: %d", idx)
	}
	
	arr[idx] = value
	return nil
}

func (ie *InstructionExecutor) handleLoadMap(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Load map value by key
	if vm.stack.Size() < 2 {
		return fmt.Errorf("stack underflow")
	}
	keyVal := vm.stack.Pop()
	mapVal := vm.stack.Pop()
	
	if mapVal.Type != runtime.ValueMap || mapVal.Map == nil {
		return fmt.Errorf("expected map, got %v", mapVal.Type)
	}
	
	if keyVal.Type != runtime.ValueString {
		return fmt.Errorf("expected string key, got %v", keyVal.Type)
	}
	
	m := *mapVal.Map
	value, ok := m[keyVal.Str]
	if !ok {
		vm.stack.Push(runtime.NewNone())
	} else {
		vm.stack.Push(value)
	}
	return nil
}

func (ie *InstructionExecutor) handleStoreMap(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Store to map by key
	if vm.stack.Size() < 3 {
		return fmt.Errorf("stack underflow")
	}
	value := vm.stack.Pop()
	keyVal := vm.stack.Pop()
	mapVal := vm.stack.Pop()
	
	if mapVal.Type != runtime.ValueMap || mapVal.Map == nil {
		return fmt.Errorf("expected map, got %v", mapVal.Type)
	}
	
	if keyVal.Type != runtime.ValueString {
		return fmt.Errorf("expected string key, got %v", keyVal.Type)
	}
	
	m := *mapVal.Map
	m[keyVal.Str] = value
	return nil
}

func (ie *InstructionExecutor) handleLoadString(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Load string constant
	if int(instr.Arg1) >= len(vm.constants) {
		return fmt.Errorf("constant index out of bounds: %d", instr.Arg1)
	}
	constVal := vm.constants[instr.Arg1]
	if constVal.Type != ir.TypeString {
		return fmt.Errorf("expected string constant, got %v", constVal.Type)
	}
	if str, ok := constVal.Value.(string); ok {
		vm.stack.Push(runtime.NewString(str))
		return nil
	}
	return fmt.Errorf("invalid string constant value")
}

func (ie *InstructionExecutor) handleBuiltin(vm *VM, instr ir.Instruction, fn ir.Function) error {
	// Builtin function call
	builtinID := instr.Arg1
	argCount := int(instr.Arg2)
	
	if vm.stack.Size() < argCount {
		return fmt.Errorf("not enough arguments for builtin: need %d, have %d", argCount, vm.stack.Size())
	}
	
	// Get arguments
	args := make([]runtime.Value, argCount)
	for i := argCount - 1; i >= 0; i-- {
		args[i] = vm.stack.Pop()
	}
	
	// Call builtin
	result, err := vm.callBuiltin(builtinID, args)
	if err != nil {
		return err
	}
	
	vm.stack.Push(result)
	return nil
}

// callBuiltin calls a builtin function
func (vm *VM) callBuiltin(builtinID uint32, args []runtime.Value) (runtime.Value, error) {
	// Builtin function IDs (can be extended)
	switch builtinID {
	case 0: // print
		return vm.builtinPrint(args)
	case 1: // len
		return vm.builtinLen(args)
	case 2: // abs
		return vm.builtinAbs(args)
	case 3: // sqrt
		return vm.builtinSqrt(args)
	default:
		return runtime.NewNone(), fmt.Errorf("unknown builtin ID: %d", builtinID)
	}
}

// Builtin functions

func (vm *VM) builtinPrint(args []runtime.Value) (runtime.Value, error) {
	if len(args) == 0 {
		return runtime.NewNone(), nil
	}
	// In a real implementation, this would print to stdout
	// For now, just return the first argument
	return args[0], nil
}

func (vm *VM) builtinLen(args []runtime.Value) (runtime.Value, error) {
	if len(args) != 1 {
		return runtime.NewNone(), fmt.Errorf("len expects 1 argument")
	}
	
	val := args[0]
	switch val.Type {
	case runtime.ValueString:
		return runtime.NewInt(int64(len(val.Str))), nil
	case runtime.ValueArray:
		if val.Array == nil {
			return runtime.NewInt(0), nil
		}
		return runtime.NewInt(int64(len(*val.Array))), nil
	case runtime.ValueMap:
		if val.Map == nil {
			return runtime.NewInt(0), nil
		}
		return runtime.NewInt(int64(len(*val.Map))), nil
	default:
		return runtime.NewNone(), fmt.Errorf("len not supported for type %v", val.Type)
	}
}

func (vm *VM) builtinAbs(args []runtime.Value) (runtime.Value, error) {
	if len(args) != 1 {
		return runtime.NewNone(), fmt.Errorf("abs expects 1 argument")
	}
	
	val := args[0]
	switch val.Type {
	case runtime.ValueInt:
		if val.Int < 0 {
			return runtime.NewInt(-val.Int), nil
		}
		return val, nil
	case runtime.ValueFloat:
		return runtime.NewFloat(math.Abs(val.Float)), nil
	default:
		return runtime.NewNone(), fmt.Errorf("abs not supported for type %v", val.Type)
	}
}

func (vm *VM) builtinSqrt(args []runtime.Value) (runtime.Value, error) {
	if len(args) != 1 {
		return runtime.NewNone(), fmt.Errorf("sqrt expects 1 argument")
	}
	
	val := args[0]
	var f float64
	switch val.Type {
	case runtime.ValueInt:
		f = float64(val.Int)
	case runtime.ValueFloat:
		f = val.Float
	default:
		return runtime.NewNone(), fmt.Errorf("sqrt not supported for type %v", val.Type)
	}
	
	if f < 0 {
		return runtime.NewNone(), fmt.Errorf("sqrt of negative number")
	}
	
	return runtime.NewFloat(math.Sqrt(f)), nil
}

// Register extended handlers
func init() {
	// These will be registered when executor is created
	// For now, they need to be added to registerHandlers
}

