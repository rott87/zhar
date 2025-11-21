package ir

import (
	"encoding/json"
	"testing"
)

func TestIRSpecRoundTrip(t *testing.T) {
	// Create module
	module := NewModule("test")
	fn := Function{
		Name: "main",
		Arity: 0,
		Instructions: []Instruction{
			{Opcode: OpLoadConst, Arg1: 0},
			{Opcode: OpAdd},
			{Opcode: OpHalt},
		},
		Constants: []Constant{
			{Type: TypeInt, Value: int64(10)},
			{Type: TypeInt, Value: int64(20)},
		},
	}
	module.AddFunction(fn)
	
	// Convert to spec
	spec := module.ToSpec()
	if spec == nil {
		t.Fatal("Expected non-nil spec")
	}
	
	// Serialize spec to JSON
	jsonData, err := json.Marshal(spec)
	if err != nil {
		t.Fatalf("Failed to marshal spec: %v", err)
	}
	
	// Deserialize from JSON
	var deserializedSpec IRSpec
	err = json.Unmarshal(jsonData, &deserializedSpec)
	if err != nil {
		t.Fatalf("Failed to unmarshal spec: %v", err)
	}
	
	// Convert back to module
	converted, err := FromSpec(&deserializedSpec)
	if err != nil {
		t.Fatalf("Failed to convert from spec: %v", err)
	}
	
	// Verify
	if converted.Name != module.Name {
		t.Errorf("Expected name %s, got %s", module.Name, converted.Name)
	}
	
	if len(converted.Functions) != 1 {
		t.Fatalf("Expected 1 function, got %d", len(converted.Functions))
	}
	
	convertedFn := converted.Functions[0]
	if convertedFn.Name != fn.Name {
		t.Errorf("Expected function name %s, got %s", fn.Name, convertedFn.Name)
	}
	
	if len(convertedFn.Instructions) != len(fn.Instructions) {
		t.Errorf("Expected %d instructions, got %d", len(fn.Instructions), len(convertedFn.Instructions))
	}
}

func TestParseOpcode(t *testing.T) {
	tests := []struct {
		input    string
		expected Opcode
		wantErr  bool
	}{
		{"ADD", OpAdd, false},
		{"SUB", OpSub, false},
		{"MUL", OpMul, false},
		{"DIV", OpDiv, false},
		{"UNKNOWN", OpNop, true},
	}
	
	for _, tt := range tests {
		t.Run(tt.input, func(t *testing.T) {
			result, err := parseOpcode(tt.input)
			if (err != nil) != tt.wantErr {
				t.Errorf("parseOpcode() error = %v, wantErr %v", err, tt.wantErr)
				return
			}
			if !tt.wantErr && result != tt.expected {
				t.Errorf("parseOpcode() = %v, want %v", result, tt.expected)
			}
		})
	}
}

func TestParseType(t *testing.T) {
	tests := []struct {
		input    string
		expected Type
		wantErr  bool
	}{
		{"Int", TypeInt, false},
		{"Float", TypeFloat, false},
		{"Bool", TypeBool, false},
		{"String", TypeString, false},
		{"UNKNOWN", TypeNone, true},
	}
	
	for _, tt := range tests {
		t.Run(tt.input, func(t *testing.T) {
			result, err := parseType(tt.input)
			if (err != nil) != tt.wantErr {
				t.Errorf("parseType() error = %v, wantErr %v", err, tt.wantErr)
				return
			}
			if !tt.wantErr && result != tt.expected {
				t.Errorf("parseType() = %v, want %v", result, tt.expected)
			}
		})
	}
}

