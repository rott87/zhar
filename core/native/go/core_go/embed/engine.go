// Package embed provides embedding API for ЖАР Go core
package embed

import (
	"fmt"
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
	"github.com/zhar-lang/zhar/core/native/go/core_go/runtime"
	"github.com/zhar-lang/zhar/core/native/go/core_go/vm"
)

// Engine represents a ЖАР execution engine for embedding
type Engine struct {
	vm *vm.VM
}

// NewEngine creates a new ЖАР engine
func NewEngine() *Engine {
	return &Engine{}
}

// LoadModule loads an IR module into the engine
func (e *Engine) LoadModule(module *ir.Module) error {
	if module == nil {
		return fmt.Errorf("module cannot be nil")
	}
	e.vm = vm.NewVM(module)
	return nil
}

// Eval evaluates ЖАР source code
// This is a placeholder - actual implementation would require a parser
func (e *Engine) Eval(source string) (Value, error) {
	return Value{}, fmt.Errorf("Eval not yet implemented - use EvalIR")
}

// EvalIR evaluates an IR module
func (e *Engine) EvalIR(module *ir.Module) (Value, error) {
	if err := e.LoadModule(module); err != nil {
		return Value{}, err
	}
	
	if err := e.vm.Execute(); err != nil {
		return Value{}, fmt.Errorf("execution error: %w", err)
	}
	
	// Get result from stack
	stack := e.vm.GetStack()
	if stack.Size() > 0 {
		return Value{Value: stack.Peek()}, nil
	}
	
	return Value{Value: runtime.NewNone()}, nil
}

// Value represents a result value
type Value struct {
	Value runtime.Value
}

// String returns the string representation
func (v Value) String() string {
	return v.Value.String()
}

// Int returns the integer value if applicable
func (v Value) Int() (int64, error) {
	if v.Value.Type != runtime.ValueInt {
		return 0, fmt.Errorf("value is not an integer")
	}
	return v.Value.Int, nil
}

// Float returns the float value if applicable
func (v Value) Float() (float64, error) {
	if v.Value.Type == runtime.ValueFloat {
		return v.Value.Float, nil
	}
	if v.Value.Type == runtime.ValueInt {
		return float64(v.Value.Int), nil
	}
	return 0, fmt.Errorf("value is not a number")
}

// Bool returns the boolean value if applicable
func (v Value) Bool() (bool, error) {
	if v.Value.Type != runtime.ValueBool {
		return false, fmt.Errorf("value is not a boolean")
	}
	return v.Value.Bool, nil
}

// String returns the string value if applicable
func (v Value) StringValue() (string, error) {
	if v.Value.Type != runtime.ValueString {
		return "", fmt.Errorf("value is not a string")
	}
	return v.Value.Str, nil
}

