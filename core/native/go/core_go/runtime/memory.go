// Package runtime provides memory management for ЖАР runtime
package runtime

import (
	"sync"
)

// MemoryPool provides object pooling for frequently allocated objects
type MemoryPool struct {
	valuePool    sync.Pool
	arrayPool    sync.Pool
	mapPool      sync.Pool
	framePool    sync.Pool
}

// NewMemoryPool creates a new memory pool
func NewMemoryPool() *MemoryPool {
	return &MemoryPool{
		valuePool: sync.Pool{
			New: func() interface{} {
				return &Value{}
			},
		},
		arrayPool: sync.Pool{
			New: func() interface{} {
				return &[]Value{}
			},
		},
		mapPool: sync.Pool{
			New: func() interface{} {
				return &map[string]Value{}
			},
		},
		framePool: sync.Pool{
			New: func() interface{} {
				return &StackFrame{}
			},
		},
	}
}

// GetValue gets a Value from the pool
func (mp *MemoryPool) GetValue() *Value {
	return mp.valuePool.Get().(*Value)
}

// PutValue returns a Value to the pool
func (mp *MemoryPool) PutValue(v *Value) {
	// Reset the value
	*v = Value{}
	mp.valuePool.Put(v)
}

// GetArray gets an array from the pool
func (mp *MemoryPool) GetArray() *[]Value {
	arr := mp.arrayPool.Get().(*[]Value)
	*arr = (*arr)[:0] // Clear but keep capacity
	return arr
}

// PutArray returns an array to the pool
func (mp *MemoryPool) PutArray(arr *[]Value) {
	if arr != nil && cap(*arr) < 1024 { // Only pool small arrays
		*arr = (*arr)[:0]
		mp.arrayPool.Put(arr)
	}
}

// GetMap gets a map from the pool
func (mp *MemoryPool) GetMap() *map[string]Value {
	m := mp.mapPool.Get().(*map[string]Value)
	// Clear the map
	for k := range *m {
		delete(*m, k)
	}
	return m
}

// PutMap returns a map to the pool
func (mp *MemoryPool) PutMap(m *map[string]Value) {
	if m != nil && len(*m) < 64 { // Only pool small maps
		for k := range *m {
			delete(*m, k)
		}
		mp.mapPool.Put(m)
	}
}

// GetFrame gets a stack frame from the pool
func (mp *MemoryPool) GetFrame() *StackFrame {
	return mp.framePool.Get().(*StackFrame)
}

// PutFrame returns a stack frame to the pool
func (mp *MemoryPool) PutFrame(f *StackFrame) {
	if f != nil {
		f.Reset()
		mp.framePool.Put(f)
	}
}

// StackFrame represents a call frame on the stack
type StackFrame struct {
	FunctionIndex uint32
	ReturnAddress uint32
	Locals        []Value
	StackBase     int // Base of stack for this frame
}

// Reset resets a stack frame for reuse
func (sf *StackFrame) Reset() {
	sf.FunctionIndex = 0
	sf.ReturnAddress = 0
	sf.StackBase = 0
	if sf.Locals != nil {
		sf.Locals = sf.Locals[:0]
	}
}

// NewStackFrame creates a new stack frame
func NewStackFrame(funcIndex, retAddr uint32, localsCount int) *StackFrame {
	return &StackFrame{
		FunctionIndex: funcIndex,
		ReturnAddress: retAddr,
		Locals:        make([]Value, 0, localsCount),
		StackBase:     0,
	}
}

