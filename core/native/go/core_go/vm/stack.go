// Package vm provides the virtual machine for executing ЖАР code
package vm

import (
	"github.com/zhar-lang/zhar/core/native/go/core_go/runtime"
)

// Stack represents the VM execution stack
// Pre-allocated for performance
type Stack struct {
	values []runtime.Value
	top    int
}

// NewStack creates a new stack with pre-allocated capacity
func NewStack(capacity int) *Stack {
	if capacity < 64 {
		capacity = 64 // Minimum capacity
	}
	return &Stack{
		values: make([]runtime.Value, 0, capacity),
		top:    -1,
	}
}

// Push pushes a value onto the stack
func (s *Stack) Push(v runtime.Value) {
	s.top++
	if s.top >= len(s.values) {
		s.values = append(s.values, v)
	} else {
		s.values[s.top] = v
	}
}

// Pop pops a value from the stack
func (s *Stack) Pop() runtime.Value {
	if s.top < 0 {
		return runtime.NewNone()
	}
	v := s.values[s.top]
	s.top--
	return v
}

// Peek returns the top value without popping
func (s *Stack) Peek() runtime.Value {
	if s.top < 0 {
		return runtime.NewNone()
	}
	return s.values[s.top]
}

// PeekN returns the value at offset n from the top
func (s *Stack) PeekN(n int) runtime.Value {
	idx := s.top - n
	if idx < 0 {
		return runtime.NewNone()
	}
	return s.values[idx]
}

// Size returns the current stack size
func (s *Stack) Size() int {
	return s.top + 1
}

// Clear clears the stack
func (s *Stack) Clear() {
	s.top = -1
}

// GetSlice returns a slice of the top n values
func (s *Stack) GetSlice(n int) []runtime.Value {
	if n <= 0 || s.top < n-1 {
		return nil
	}
	start := s.top - n + 1
	return s.values[start : s.top+1]
}

// Drop drops n values from the stack
func (s *Stack) Drop(n int) {
	if n > 0 {
		s.top -= n
		if s.top < -1 {
			s.top = -1
		}
	}
}

