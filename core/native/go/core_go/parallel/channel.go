// Package parallel provides channels for inter-task communication
package parallel

import (
	"context"
)

// Channel represents a typed channel for communication between tasks
type Channel[T any] struct {
	ch chan T
}

// NewChannel creates a new channel with the specified buffer size
func NewChannel[T any](bufferSize int) *Channel[T] {
	if bufferSize < 0 {
		bufferSize = 0
	}
	return &Channel[T]{
		ch: make(chan T, bufferSize),
	}
}

// Send sends a value to the channel
func (c *Channel[T]) Send(ctx context.Context, value T) error {
	select {
	case <-ctx.Done():
		return ctx.Err()
	case c.ch <- value:
		return nil
	}
}

// Receive receives a value from the channel
func (c *Channel[T]) Receive(ctx context.Context) (T, error) {
	var zero T
	select {
	case <-ctx.Done():
		return zero, ctx.Err()
	case value := <-c.ch:
		return value, nil
	}
}

// TrySend attempts to send without blocking
func (c *Channel[T]) TrySend(value T) bool {
	select {
	case c.ch <- value:
		return true
	default:
		return false
	}
}

// TryReceive attempts to receive without blocking
func (c *Channel[T]) TryReceive() (T, bool) {
	var zero T
	select {
	case value := <-c.ch:
		return value, true
	default:
		return zero, false
	}
}

// Close closes the channel
func (c *Channel[T]) Close() {
	close(c.ch)
}

// Len returns the number of elements in the channel buffer
func (c *Channel[T]) Len() int {
	return len(c.ch)
}

// Cap returns the channel capacity
func (c *Channel[T]) Cap() int {
	return cap(c.ch)
}

