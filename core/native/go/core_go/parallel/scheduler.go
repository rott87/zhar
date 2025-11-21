// Package parallel provides parallel execution capabilities for ЖАР
package parallel

import (
	"context"
	"runtime"
	"sync"
)

// Task represents a task to be executed
type Task interface {
	Execute() (interface{}, error)
}

// TaskFunc is a function that can be used as a task
type TaskFunc func() (interface{}, error)

// Execute implements the Task interface
func (f TaskFunc) Execute() (interface{}, error) {
	return f()
}

// Scheduler manages task execution with goroutines
type Scheduler struct {
	maxWorkers int
	taskQueue  chan Task
	resultChan chan TaskResult
	wg         sync.WaitGroup
	ctx        context.Context
	cancel     context.CancelFunc
}

// TaskResult represents the result of a task execution
type TaskResult struct {
	Result interface{}
	Error  error
	TaskID int
}

// NewScheduler creates a new task scheduler
func NewScheduler(maxWorkers int) *Scheduler {
	if maxWorkers <= 0 {
		maxWorkers = runtime.NumCPU()
	}
	
	ctx, cancel := context.WithCancel(context.Background())
	
	return &Scheduler{
		maxWorkers: maxWorkers,
		taskQueue:  make(chan Task, maxWorkers*2),
		resultChan: make(chan TaskResult, maxWorkers*2),
		ctx:        ctx,
		cancel:     cancel,
	}
}

// Start starts the scheduler workers
func (s *Scheduler) Start() {
	for i := 0; i < s.maxWorkers; i++ {
		s.wg.Add(1)
		go s.worker(i)
	}
}

// worker is a worker goroutine that processes tasks
func (s *Scheduler) worker(id int) {
	defer s.wg.Done()
	
	for {
		select {
		case <-s.ctx.Done():
			return
		case task, ok := <-s.taskQueue:
			if !ok {
				return
			}
			
			result, err := task.Execute()
			s.resultChan <- TaskResult{
				Result: result,
				Error:  err,
				TaskID: id,
			}
		}
	}
}

// Submit submits a task for execution
func (s *Scheduler) Submit(task Task) error {
	select {
	case <-s.ctx.Done():
		return s.ctx.Err()
	case s.taskQueue <- task:
		return nil
	}
}

// SubmitFunc submits a function as a task
func (s *Scheduler) SubmitFunc(fn func() (interface{}, error)) error {
	return s.Submit(TaskFunc(fn))
}

// Results returns a channel for receiving task results
func (s *Scheduler) Results() <-chan TaskResult {
	return s.resultChan
}

// Wait waits for all submitted tasks to complete
func (s *Scheduler) Wait() {
	close(s.taskQueue)
	s.wg.Wait()
	close(s.resultChan)
}

// Shutdown gracefully shuts down the scheduler
func (s *Scheduler) Shutdown() {
	s.cancel()
	s.Wait()
}

// SetMaxWorkers sets the maximum number of workers
func (s *Scheduler) SetMaxWorkers(n int) {
	if n > 0 && n != s.maxWorkers {
		// Restart with new worker count
		s.Shutdown()
		s.maxWorkers = n
		s.taskQueue = make(chan Task, n*2)
		s.resultChan = make(chan TaskResult, n*2)
		s.ctx, s.cancel = context.WithCancel(context.Background())
		s.Start()
	}
}

// GetMaxWorkers returns the current maximum number of workers
func (s *Scheduler) GetMaxWorkers() int {
	return s.maxWorkers
}

