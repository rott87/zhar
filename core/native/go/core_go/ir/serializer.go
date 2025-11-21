package ir

import (
	"encoding/json"
	"fmt"
	"io"
)

// SerializeModule serializes a module to JSON
func SerializeModule(module *Module) ([]byte, error) {
	return json.Marshal(module)
}

// DeserializeModule deserializes a module from JSON
func DeserializeModule(data []byte) (*Module, error) {
	var module Module
	if err := json.Unmarshal(data, &module); err != nil {
		return nil, fmt.Errorf("failed to deserialize module: %w", err)
	}
	return &module, nil
}

// WriteModule writes a module to a writer in JSON format
func WriteModule(w io.Writer, module *Module) error {
	encoder := json.NewEncoder(w)
	encoder.SetIndent("", "  ")
	return encoder.Encode(module)
}

// ReadModule reads a module from a reader in JSON format
func ReadModule(r io.Reader) (*Module, error) {
	var module Module
	decoder := json.NewDecoder(r)
	if err := decoder.Decode(&module); err != nil {
		return nil, fmt.Errorf("failed to read module: %w", err)
	}
	return &module, nil
}

// SerializeInstruction serializes a single instruction (for debugging)
func SerializeInstruction(instr Instruction) string {
	return fmt.Sprintf("%s %d %d", instr.Opcode.String(), instr.Arg1, instr.Arg2)
}

// SerializeFunction serializes a function to JSON (for debugging)
func SerializeFunction(fn Function) ([]byte, error) {
	return json.Marshal(fn)
}

