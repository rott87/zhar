package runtime

import (
	"testing"
)

func TestNewInt(t *testing.T) {
	v := NewInt(42)
	if v.Type != ValueInt {
		t.Errorf("Expected ValueInt, got %v", v.Type)
	}
	if v.Int != 42 {
		t.Errorf("Expected 42, got %d", v.Int)
	}
}

func TestNewFloat(t *testing.T) {
	v := NewFloat(3.14)
	if v.Type != ValueFloat {
		t.Errorf("Expected ValueFloat, got %v", v.Type)
	}
	if v.Float != 3.14 {
		t.Errorf("Expected 3.14, got %f", v.Float)
	}
}

func TestNewBool(t *testing.T) {
	v := NewBool(true)
	if v.Type != ValueBool {
		t.Errorf("Expected ValueBool, got %v", v.Type)
	}
	if !v.Bool {
		t.Errorf("Expected true, got false")
	}
}

func TestNewString(t *testing.T) {
	v := NewString("hello")
	if v.Type != ValueString {
		t.Errorf("Expected ValueString, got %v", v.Type)
	}
	if v.Str != "hello" {
		t.Errorf("Expected 'hello', got '%s'", v.Str)
	}
}

func TestIsTruthy(t *testing.T) {
	tests := []struct {
		name     string
		value    Value
		expected bool
	}{
		{"None", NewNone(), false},
		{"Int 0", NewInt(0), false},
		{"Int 1", NewInt(1), true},
		{"Float 0", NewFloat(0.0), false},
		{"Float 1", NewFloat(1.0), true},
		{"Bool false", NewBool(false), false},
		{"Bool true", NewBool(true), true},
		{"Empty string", NewString(""), false},
		{"Non-empty string", NewString("x"), true},
		{"Empty array", NewArray([]Value{}), false},
		{"Non-empty array", NewArray([]Value{NewInt(1)}), true},
	}
	
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			result := tt.value.IsTruthy()
			if result != tt.expected {
				t.Errorf("Expected %v, got %v", tt.expected, result)
			}
		})
	}
}

func TestEqual(t *testing.T) {
	tests := []struct {
		name     string
		a        Value
		b        Value
		expected bool
	}{
		{"Int equal", NewInt(42), NewInt(42), true},
		{"Int not equal", NewInt(42), NewInt(43), false},
		{"Float equal", NewFloat(3.14), NewFloat(3.14), true},
		{"Float not equal", NewFloat(3.14), NewFloat(3.15), false},
		{"Bool equal", NewBool(true), NewBool(true), true},
		{"Bool not equal", NewBool(true), NewBool(false), false},
		{"String equal", NewString("hello"), NewString("hello"), true},
		{"String not equal", NewString("hello"), NewString("world"), false},
		{"Different types", NewInt(42), NewFloat(42.0), false},
		{"None equal", NewNone(), NewNone(), true},
	}
	
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			result := tt.a.Equal(tt.b)
			if result != tt.expected {
				t.Errorf("Expected %v, got %v", tt.expected, result)
			}
		})
	}
}

func TestString(t *testing.T) {
	tests := []struct {
		name     string
		value    Value
		expected string
	}{
		{"Int", NewInt(42), "42"},
		{"Float", NewFloat(3.14), "3.14"},
		{"Bool true", NewBool(true), "true"},
		{"Bool false", NewBool(false), "false"},
		{"String", NewString("hello"), "hello"},
		{"None", NewNone(), "None"},
	}
	
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			result := tt.value.String()
			if result != tt.expected {
				t.Errorf("Expected '%s', got '%s'", tt.expected, result)
			}
		})
	}
}

