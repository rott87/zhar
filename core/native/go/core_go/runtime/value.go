// Package runtime provides runtime types and value representation for ЖАР
package runtime

import (
	"fmt"
	"reflect"
)

// Value represents a ЖАР runtime value
// Using concrete types instead of interface{} for performance
type Value struct {
	Type  ValueType
	Int   int64
	Float float64
	Bool  bool
	Str   string
	Array *[]Value
	Map   *map[string]Value
	Func  *FunctionRef
	Obj   *ObjectRef
}

// ValueType represents the type of a Value
type ValueType uint8

const (
	ValueNone ValueType = iota
	ValueInt
	ValueFloat
	ValueBool
	ValueString
	ValueArray
	ValueMap
	ValueFunction
	ValueObject
)

// String returns the string representation of a ValueType
func (vt ValueType) String() string {
	names := map[ValueType]string{
		ValueNone:     "None",
		ValueInt:      "Int",
		ValueFloat:    "Float",
		ValueBool:     "Bool",
		ValueString:   "String",
		ValueArray:    "Array",
		ValueMap:      "Map",
		ValueFunction: "Function",
		ValueObject:   "Object",
	}
	if name, ok := names[vt]; ok {
		return name
	}
	return fmt.Sprintf("Unknown(%d)", vt)
}

// FunctionRef references a function
type FunctionRef struct {
	ModuleName string
	FuncIndex  uint32
}

// ObjectRef references an object
type ObjectRef struct {
	ID   uint64
	Data map[string]Value
}

// NewInt creates a new integer value
func NewInt(v int64) Value {
	return Value{Type: ValueInt, Int: v}
}

// NewFloat creates a new float value
func NewFloat(v float64) Value {
	return Value{Type: ValueFloat, Float: v}
}

// NewBool creates a new boolean value
func NewBool(v bool) Value {
	return Value{Type: ValueBool, Bool: v}
}

// NewString creates a new string value
func NewString(v string) Value {
	return Value{Type: ValueString, Str: v}
}

// NewArray creates a new array value
func NewArray(v []Value) Value {
	return Value{Type: ValueArray, Array: &v}
}

// NewMap creates a new map value
func NewMap(v map[string]Value) Value {
	return Value{Type: ValueMap, Map: &v}
}

// NewNone creates a new None value
func NewNone() Value {
	return Value{Type: ValueNone}
}

// IsTruthy returns true if the value is truthy
func (v Value) IsTruthy() bool {
	switch v.Type {
	case ValueNone:
		return false
	case ValueBool:
		return v.Bool
	case ValueInt:
		return v.Int != 0
	case ValueFloat:
		return v.Float != 0.0
	case ValueString:
		return len(v.Str) > 0
	case ValueArray:
		return v.Array != nil && len(*v.Array) > 0
	case ValueMap:
		return v.Map != nil && len(*v.Map) > 0
	default:
		return true
	}
}

// String returns the string representation of a Value
func (v Value) String() string {
	switch v.Type {
	case ValueNone:
		return "None"
	case ValueInt:
		return fmt.Sprintf("%d", v.Int)
	case ValueFloat:
		return fmt.Sprintf("%g", v.Float)
	case ValueBool:
		if v.Bool {
			return "true"
		}
		return "false"
	case ValueString:
		return v.Str
	case ValueArray:
		if v.Array == nil {
			return "[]"
		}
		return fmt.Sprintf("%v", *v.Array)
	case ValueMap:
		if v.Map == nil {
			return "{}"
		}
		return fmt.Sprintf("%v", *v.Map)
	default:
		return fmt.Sprintf("<%s>", v.Type)
	}
}

// Equal checks if two values are equal
func (v Value) Equal(other Value) bool {
	if v.Type != other.Type {
		return false
	}
	switch v.Type {
	case ValueNone:
		return true
	case ValueInt:
		return v.Int == other.Int
	case ValueFloat:
		return v.Float == other.Float
	case ValueBool:
		return v.Bool == other.Bool
	case ValueString:
		return v.Str == other.Str
	case ValueArray:
		if v.Array == nil || other.Array == nil {
			return v.Array == other.Array
		}
		return reflect.DeepEqual(*v.Array, *other.Array)
	case ValueMap:
		if v.Map == nil || other.Map == nil {
			return v.Map == other.Map
		}
		return reflect.DeepEqual(*v.Map, *other.Map)
	default:
		return false
	}
}

// Type returns the type name as string
func (v Value) TypeName() string {
	return v.Type.String()
}

