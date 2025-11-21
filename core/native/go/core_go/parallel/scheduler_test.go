package parallel

import (
	"testing"
	"time"
)

func TestSchedulerBasic(t *testing.T) {
	scheduler := NewScheduler(2)
	scheduler.Start()
	defer scheduler.Shutdown()
	
	// Submit a simple task
	err := scheduler.SubmitFunc(func() (interface{}, error) {
		return "result", nil
	})
	if err != nil {
		t.Fatalf("Failed to submit task: %v", err)
	}
	
	// Get result
	select {
	case result := <-scheduler.Results():
		if result.Error != nil {
			t.Fatalf("Task failed: %v", result.Error)
		}
		if result.Result != "result" {
			t.Errorf("Expected 'result', got %v", result.Result)
		}
	case <-time.After(1 * time.Second):
		t.Fatal("Timeout waiting for result")
	}
}

func TestSchedulerMultipleTasks(t *testing.T) {
	scheduler := NewScheduler(4)
	scheduler.Start()
	defer scheduler.Shutdown()
	
	// Submit multiple tasks
	for i := 0; i < 10; i++ {
		taskID := i
		scheduler.SubmitFunc(func() (interface{}, error) {
			return taskID, nil
		})
	}
	
	// Collect results
	results := make(map[int]bool)
	for i := 0; i < 10; i++ {
		select {
		case result := <-scheduler.Results():
			if result.Error != nil {
				t.Fatalf("Task failed: %v", result.Error)
			}
			id := result.Result.(int)
			results[id] = true
		case <-time.After(2 * time.Second):
			t.Fatalf("Timeout waiting for result %d", i)
		}
	}
	
	// Verify all results received
	if len(results) != 10 {
		t.Errorf("Expected 10 results, got %d", len(results))
	}
}

func TestSchedulerErrorHandling(t *testing.T) {
	scheduler := NewScheduler(2)
	scheduler.Start()
	defer scheduler.Shutdown()
	
	// Submit a task that fails
	scheduler.SubmitFunc(func() (interface{}, error) {
		return nil, &testError{msg: "test error"}
	})
	
	// Get result
	select {
	case result := <-scheduler.Results():
		if result.Error == nil {
			t.Fatal("Expected error, got nil")
		}
		if result.Error.Error() != "test error" {
			t.Errorf("Expected 'test error', got '%s'", result.Error.Error())
		}
	case <-time.After(1 * time.Second):
		t.Fatal("Timeout waiting for result")
	}
}

type testError struct {
	msg string
}

func (e *testError) Error() string {
	return e.msg
}

func TestSchedulerSetMaxWorkers(t *testing.T) {
	scheduler := NewScheduler(2)
	if scheduler.GetMaxWorkers() != 2 {
		t.Errorf("Expected 2 workers, got %d", scheduler.GetMaxWorkers())
	}
	
	scheduler.SetMaxWorkers(4)
	if scheduler.GetMaxWorkers() != 4 {
		t.Errorf("Expected 4 workers, got %d", scheduler.GetMaxWorkers())
	}
}

