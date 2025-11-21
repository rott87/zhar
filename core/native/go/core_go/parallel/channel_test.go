package parallel

import (
	"context"
	"testing"
	"time"
)

func TestChannelBasic(t *testing.T) {
	ch := NewChannel[int](10)
	defer ch.Close()
	
	ctx := context.Background()
	
	// Send
	err := ch.Send(ctx, 42)
	if err != nil {
		t.Fatalf("Failed to send: %v", err)
	}
	
	// Receive
	val, err := ch.Receive(ctx)
	if err != nil {
		t.Fatalf("Failed to receive: %v", err)
	}
	if val != 42 {
		t.Errorf("Expected 42, got %d", val)
	}
}

func TestChannelTrySend(t *testing.T) {
	ch := NewChannel[int](1)
	defer ch.Close()
	
	// First send should succeed
	if !ch.TrySend(1) {
		t.Error("Expected TrySend to succeed")
	}
	
	// Second send should fail (buffer full)
	if ch.TrySend(2) {
		t.Error("Expected TrySend to fail")
	}
}

func TestChannelTryReceive(t *testing.T) {
	ch := NewChannel[int](10)
	defer ch.Close()
	
	// Receive from empty channel should fail
	val, ok := ch.TryReceive()
	if ok {
		t.Errorf("Expected TryReceive to fail, got %d", val)
	}
	
	// Send then receive
	ch.TrySend(42)
	val, ok = ch.TryReceive()
	if !ok {
		t.Error("Expected TryReceive to succeed")
	}
	if val != 42 {
		t.Errorf("Expected 42, got %d", val)
	}
}

func TestChannelContextCancel(t *testing.T) {
	ch := NewChannel[int](10)
	defer ch.Close()
	
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	
	// Send should fail with context error
	err := ch.Send(ctx, 42)
	if err == nil {
		t.Error("Expected Send to fail with context error")
	}
	if err != context.Canceled {
		t.Errorf("Expected context.Canceled, got %v", err)
	}
	
	// Receive should also fail
	_, err = ch.Receive(ctx)
	if err == nil {
		t.Error("Expected Receive to fail with context error")
	}
}

func TestChannelLenCap(t *testing.T) {
	ch := NewChannel[int](5)
	defer ch.Close()
	
	if ch.Cap() != 5 {
		t.Errorf("Expected capacity 5, got %d", ch.Cap())
	}
	
	if ch.Len() != 0 {
		t.Errorf("Expected length 0, got %d", ch.Len())
	}
	
	ch.TrySend(1)
	ch.TrySend(2)
	
	if ch.Len() != 2 {
		t.Errorf("Expected length 2, got %d", ch.Len())
	}
}

