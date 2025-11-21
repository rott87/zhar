package golden

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"testing"
	"time"
	
	"github.com/zhar-lang/zhar/core/native/go/core_go/embed"
	"github.com/zhar-lang/zhar/core/native/go/core_go/ir"
	"github.com/zhar-lang/zhar/core/native/go/core_go/runtime"
)

// GoldenTestCase represents a single golden test case
type GoldenTestCase struct {
	Name     string      `json:"name"`
	IR       *ir.Module  `json:"-"`
	Expected interface{} `json:"expected"`
	Skip     bool        `json:"skip,omitempty"`
}

// GoldenTestSuite represents a collection of golden test cases
type GoldenTestSuite struct {
	Version string          `json:"version"`
	Tests   []GoldenTestCase `json:"tests"`
}

// getGoldenDir returns the directory containing golden test files
func getGoldenDir() string {
	// Try to find golden directory relative to current directory
	dir, _ := os.Getwd()
	
	// Look for golden directory
	for {
		goldenPath := filepath.Join(dir, "golden")
		if info, err := os.Stat(goldenPath); err == nil && info.IsDir() {
			return goldenPath
		}
		
		parent := filepath.Dir(dir)
		if parent == dir {
			break
		}
		dir = parent
	}
	
	// Fallback: create golden directory in current directory
	return "golden"
}

// loadGoldenTest loads a golden test case from JSON file
func loadGoldenTest(filename string) (*GoldenTestCase, error) {
	data, err := os.ReadFile(filename)
	if err != nil {
		return nil, err
	}
	
	var testCase GoldenTestCase
	if err := json.Unmarshal(data, &testCase); err != nil {
		return nil, err
	}
	
	// Load IR module if specified
	if testCase.IR == nil {
		// Try to load IR from separate file
		irFile := filename[:len(filename)-5] + "_ir.json"
		if irData, err := os.ReadFile(irFile); err == nil {
			module, err := ir.DeserializeModule(irData)
			if err != nil {
				return nil, fmt.Errorf("failed to deserialize IR: %w", err)
			}
			testCase.IR = module
		}
	}
	
	return &testCase, nil
}

// saveGoldenTest saves a golden test case to JSON file
func saveGoldenTest(filename string, testCase *GoldenTestCase) error {
	// Save test case (without IR)
	testData := map[string]interface{}{
		"name":     testCase.Name,
		"expected": testCase.Expected,
		"skip":     testCase.Skip,
	}
	
	data, err := json.MarshalIndent(testData, "", "  ")
	if err != nil {
		return err
	}
	
	if err := os.WriteFile(filename, data, 0644); err != nil {
		return err
	}
	
	// Save IR separately if present
	if testCase.IR != nil {
		irFile := filename[:len(filename)-5] + "_ir.json"
		irData, err := ir.SerializeModule(testCase.IR)
		if err != nil {
			return err
		}
		return os.WriteFile(irFile, irData, 0644)
	}
	
	return nil
}

// createGoldenTestCases creates basic golden test cases
func createGoldenTestCases() []GoldenTestCase {
	return []GoldenTestCase{
		{
			Name: "simple_arithmetic",
			IR: createArithmeticModule(),
			Expected: 30,
		},
		{
			Name: "conditional_true",
			IR: createConditionalModule(true),
			Expected: 100,
		},
		{
			Name: "conditional_false",
			IR: createConditionalModule(false),
			Expected: 200,
		},
		{
			Name: "function_call",
			IR: createFunctionCallModule(),
			Expected: 15,
		},
		{
			Name: "complex_arithmetic",
			IR: createComplexArithmeticModule(),
			Expected: 150,
		},
	}
}

// createArithmeticModule creates a simple arithmetic IR module
func createArithmeticModule() *ir.Module {
	module := ir.NewModule("arithmetic")
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0}, // 10
			{Opcode: ir.OpLoadConst, Arg1: 1}, // 20
			{Opcode: ir.OpAdd},                 // 30
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
			{Type: ir.TypeInt, Value: int64(20)},
		},
	}
	module.AddFunction(fn)
	return module
}

// createConditionalModule creates a conditional IR module
func createConditionalModule(condition bool) *ir.Module {
	module := ir.NewModule("conditional")
	
	var instructions []ir.Instruction
	if condition {
		// if (10 > 5) return 100 else return 200
		instructions = []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0}, // 10
			{Opcode: ir.OpLoadConst, Arg1: 1}, // 5
			{Opcode: ir.OpGt},                 // 10 > 5 = true
			{Opcode: ir.OpJumpIfFalse, Arg1: 6}, // Jump to else if false
			{Opcode: ir.OpLoadConst, Arg1: 2}, // 100
			{Opcode: ir.OpJump, Arg1: 7},      // Jump to end
			{Opcode: ir.OpLoadConst, Arg1: 3}, // 200
			{Opcode: ir.OpHalt},
		}
	} else {
		// Same structure but with reversed condition
		instructions = []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0}, // 10
			{Opcode: ir.OpLoadConst, Arg1: 1}, // 5
			{Opcode: ir.OpLt},                 // 10 < 5 = false
			{Opcode: ir.OpJumpIfFalse, Arg1: 6}, // Jump to else
			{Opcode: ir.OpLoadConst, Arg1: 2}, // 100
			{Opcode: ir.OpJump, Arg1: 7},      // Jump to end
			{Opcode: ir.OpLoadConst, Arg1: 3}, // 200
			{Opcode: ir.OpHalt},
		}
	}
	
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: instructions,
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
			{Type: ir.TypeInt, Value: int64(5)},
			{Type: ir.TypeInt, Value: int64(100)},
			{Type: ir.TypeInt, Value: int64(200)},
		},
	}
	module.AddFunction(fn)
	return module
}

// createFunctionCallModule creates a function call IR module
func createFunctionCallModule() *ir.Module {
	module := ir.NewModule("function_call")
	
	// Function that adds 10 to its argument
	add10 := ir.Function{
		Name: "add10",
		Arity: 1,
		Locals: 1,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoad, Arg1: 0},      // Load arg0
			{Opcode: ir.OpLoadConst, Arg1: 0}, // Load 10
			{Opcode: ir.OpAdd},                 // Add
			{Opcode: ir.OpReturn},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
		},
	}
	
	// Main function that calls add10(5)
	main := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 1}, // Load 5
			{Opcode: ir.OpCall, Arg1: 0, Arg2: 1}, // Call add10 with 1 arg
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
			{Type: ir.TypeInt, Value: int64(5)},
		},
	}
	
	module.AddFunction(add10)
	module.AddFunction(main)
	return module
}

// createComplexArithmeticModule creates a complex arithmetic IR module
func createComplexArithmeticModule() *ir.Module {
	module := ir.NewModule("complex_arithmetic")
	fn := ir.Function{
		Name: "main",
		Arity: 0,
		Instructions: []ir.Instruction{
			{Opcode: ir.OpLoadConst, Arg1: 0}, // 10
			{Opcode: ir.OpLoadConst, Arg1: 1}, // 20
			{Opcode: ir.OpAdd},                 // 30
			{Opcode: ir.OpLoadConst, Arg1: 2}, // 5
			{Opcode: ir.OpMul},                 // 150
			{Opcode: ir.OpHalt},
		},
		Constants: []ir.Constant{
			{Type: ir.TypeInt, Value: int64(10)},
			{Type: ir.TypeInt, Value: int64(20)},
			{Type: ir.TypeInt, Value: int64(5)},
		},
	}
	module.AddFunction(fn)
	return module
}

// compareValues compares actual and expected values
func compareValues(actual runtime.Value, expected interface{}) error {
	switch exp := expected.(type) {
	case int:
		if actual.Type != runtime.ValueInt {
			return fmt.Errorf("expected int, got %v", actual.Type)
		}
		if actual.Int != int64(exp) {
			return fmt.Errorf("expected %d, got %d", exp, actual.Int)
		}
	case int64:
		if actual.Type != runtime.ValueInt {
			return fmt.Errorf("expected int, got %v", actual.Type)
		}
		if actual.Int != exp {
			return fmt.Errorf("expected %d, got %d", exp, actual.Int)
		}
	case float64:
		if actual.Type != runtime.ValueFloat {
			return fmt.Errorf("expected float, got %v", actual.Type)
		}
		if actual.Float != exp {
			return fmt.Errorf("expected %f, got %f", exp, actual.Float)
		}
	case bool:
		if actual.Type != runtime.ValueBool {
			return fmt.Errorf("expected bool, got %v", actual.Type)
		}
		if actual.Bool != exp {
			return fmt.Errorf("expected %v, got %v", exp, actual.Bool)
		}
	case string:
		if actual.Type != runtime.ValueString {
			return fmt.Errorf("expected string, got %v", actual.Type)
		}
		if actual.Str != exp {
			return fmt.Errorf("expected %q, got %q", exp, actual.Str)
		}
	default:
		return fmt.Errorf("unsupported expected type: %T", expected)
	}
	return nil
}

// TestGoldenTests runs all golden test cases
func TestGoldenTests(t *testing.T) {
	goldenDir := getGoldenDir()
	
	// Create golden directory if it doesn't exist
	if err := os.MkdirAll(goldenDir, 0755); err != nil {
		t.Fatalf("Failed to create golden directory: %v", err)
	}
	
	// Get or create test cases
	testCases := createGoldenTestCases()
	
	for _, testCase := range testCases {
		t.Run(testCase.Name, func(t *testing.T) {
			if testCase.Skip {
				t.Skip("Test case marked as skip")
			}
			
			// Load or create golden file
			goldenFile := filepath.Join(goldenDir, testCase.Name+".json")
			
			var expected interface{}
			if data, err := os.ReadFile(goldenFile); err == nil {
				// Load existing golden file
				var saved struct {
					Expected interface{} `json:"expected"`
				}
				if err := json.Unmarshal(data, &saved); err == nil {
					expected = saved.Expected
				} else {
					expected = testCase.Expected
				}
			} else {
				// Create new golden file
				expected = testCase.Expected
				if err := saveGoldenTest(goldenFile, &testCase); err != nil {
					t.Logf("Warning: Failed to save golden file: %v", err)
				}
			}
			
			// Execute IR module
			engine := embed.NewEngine()
			result, err := engine.EvalIR(testCase.IR)
			if err != nil {
				t.Fatalf("Execution failed: %v", err)
			}
			
			// Compare with expected value
			if err := compareValues(result.Value, expected); err != nil {
				t.Errorf("Value mismatch: %v", err)
				t.Logf("Actual: %v (type: %v)", result.Value, result.Value.Type)
				t.Logf("Expected: %v", expected)
			}
		})
	}
}

// TestGoldenTestPerformance tests that golden tests execute quickly
func TestGoldenTestPerformance(t *testing.T) {
	testCases := createGoldenTestCases()
	
	for _, testCase := range testCases {
		if testCase.Skip {
			continue
		}
		
		t.Run(testCase.Name+"_performance", func(t *testing.T) {
			engine := embed.NewEngine()
			
			// Measure execution time
			start := time.Now()
			_, err := engine.EvalIR(testCase.IR)
			elapsed := time.Since(start)
			
			if err != nil {
				t.Fatalf("Execution failed: %v", err)
			}
			
			// Golden tests should execute under 1 second
			if elapsed > 1*time.Second {
				t.Errorf("Test took too long: %v (expected < 1s)", elapsed)
			}
			
			t.Logf("Execution time: %v", elapsed)
		})
	}
}

