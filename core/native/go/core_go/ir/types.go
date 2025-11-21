// Package ir provides IR/ZIR structures and types for ЖАР Go core
package ir

import (
	"fmt"
)

// Opcode represents a ZIR instruction opcode
type Opcode uint8

const (
	// Arithmetic operations
	OpAdd Opcode = iota
	OpSub
	OpMul
	OpDiv
	OpMod
	OpPow

	// Comparison operations
	OpEq
	OpNe
	OpLt
	OpLe
	OpGt
	OpGe

	// Logical operations
	OpAnd
	OpOr
	OpNot

	// Stack operations
	OpPush
	OpPop
	OpDup
	OpSwap

	// Variable operations
	OpLoad
	OpStore
	OpLoadGlobal
	OpStoreGlobal

	// Control flow
	OpJump
	OpJumpIfFalse
	OpJumpIfTrue
	OpCall
	OpReturn

	// Data operations
	OpLoadConst
	OpLoadString
	OpLoadArray
	OpStoreArray
	OpLoadMap
	OpStoreMap

	// Builtin operations
	OpBuiltin

	// Special
	OpNop
	OpHalt
)

// String returns the string representation of an opcode
func (op Opcode) String() string {
	names := map[Opcode]string{
		OpAdd: "ADD", OpSub: "SUB", OpMul: "MUL", OpDiv: "DIV", OpMod: "MOD", OpPow: "POW",
		OpEq: "EQ", OpNe: "NE", OpLt: "LT", OpLe: "LE", OpGt: "GT", OpGe: "GE",
		OpAnd: "AND", OpOr: "OR", OpNot: "NOT",
		OpPush: "PUSH", OpPop: "POP", OpDup: "DUP", OpSwap: "SWAP",
		OpLoad: "LOAD", OpStore: "STORE", OpLoadGlobal: "LOAD_GLOBAL", OpStoreGlobal: "STORE_GLOBAL",
		OpJump: "JUMP", OpJumpIfFalse: "JUMP_IF_FALSE", OpJumpIfTrue: "JUMP_IF_TRUE",
		OpCall: "CALL", OpReturn: "RETURN",
		OpLoadConst: "LOAD_CONST", OpLoadString: "LOAD_STRING",
		OpLoadArray: "LOAD_ARRAY", OpStoreArray: "STORE_ARRAY",
		OpLoadMap: "LOAD_MAP", OpStoreMap: "STORE_MAP",
		OpBuiltin: "BUILTIN",
		OpNop: "NOP", OpHalt: "HALT",
	}
	if name, ok := names[op]; ok {
		return name
	}
	return fmt.Sprintf("UNKNOWN(%d)", op)
}

// Instruction represents a single ZIR instruction
// Using struct-of-arrays approach for better cache locality
type Instruction struct {
	Opcode Opcode
	Arg1   uint32 // First argument (can be index, offset, etc.)
	Arg2   uint32 // Second argument (optional)
	Line   uint32 // Source line number for debugging
}

// Type represents a ЖАР type
type Type uint8

const (
	TypeNone Type = iota
	TypeInt
	TypeFloat
	TypeBool
	TypeString
	TypeArray
	TypeMap
	TypeFunction
	TypeObject
	TypeAny
)

// String returns the string representation of a type
func (t Type) String() string {
	names := map[Type]string{
		TypeNone:     "None",
		TypeInt:      "Int",
		TypeFloat:    "Float",
		TypeBool:     "Bool",
		TypeString:   "String",
		TypeArray:    "Array",
		TypeMap:      "Map",
		TypeFunction: "Function",
		TypeObject:   "Object",
		TypeAny:      "Any",
	}
	if name, ok := names[t]; ok {
		return name
	}
	return fmt.Sprintf("Unknown(%d)", t)
}

// Constant represents a compile-time constant
type Constant struct {
	Type  Type
	Value interface{} // int64, float64, string, bool, etc.
}

// Function represents a ЖАР function in IR
type Function struct {
	Name       string
	Arity      uint8      // Number of parameters
	Locals     uint16     // Number of local variables
	Instructions []Instruction
	Constants   []Constant
	LineStart  uint32
	LineEnd    uint32
}

// Module represents a complete ЖАР module in IR
type Module struct {
	Name      string
	Functions []Function
	Globals   []Global
	Constants []Constant
	Metadata  map[string]interface{}
}

// Global represents a global variable
type Global struct {
	Name string
	Type Type
}

// NewModule creates a new empty module
func NewModule(name string) *Module {
	return &Module{
		Name:      name,
		Functions: make([]Function, 0),
		Globals:   make([]Global, 0),
		Constants: make([]Constant, 0),
		Metadata:  make(map[string]interface{}),
	}
}

// AddFunction adds a function to the module
func (m *Module) AddFunction(fn Function) {
	m.Functions = append(m.Functions, fn)
}

// AddGlobal adds a global variable to the module
func (m *Module) AddGlobal(g Global) {
	m.Globals = append(m.Globals, g)
}

// AddConstant adds a constant to the module
func (m *Module) AddConstant(c Constant) {
	m.Constants = append(m.Constants, c)
}

