// Package embed provides the public API for embedding ЖАР
package embed

import (
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
)

// API provides the main entry point for embedding ЖАР in Go applications
var (
	// Version information
	Version = "2.2.0"
)

// Eval evaluates ЖАР source code and returns a result
// This is a convenience function that creates an engine, loads, and executes
func Eval(source string) (Value, error) {
	engine := NewEngine()
	return engine.Eval(source)
}

// EvalIR evaluates an IR module and returns a result
func EvalIR(module *ir.Module) (Value, error) {
	engine := NewEngine()
	return engine.EvalIR(module)
}

