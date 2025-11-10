use criterion::{black_box, criterion_group, criterion_main, Criterion, BenchmarkId};
use zhar_core::multithreading::{WorkStealingScheduler, Task, TaskPriority, TaskResult, TaskId};
use std::time::Duration;
use std::sync::atomic::{AtomicUsize, Ordering};

struct SimpleTask {
    id: TaskId,
    work_amount: usize,
    result: std::sync::Arc<AtomicUsize>,
}

impl Task for SimpleTask {
    fn execute(&self) -> zhar_core::error::ZharResult<TaskResult> {
        let mut sum = 0;
        for i in 0..self.work_amount {
            sum = sum.wrapping_add(i);
        }
        self.result.store(sum, Ordering::Relaxed);
        Ok(TaskResult::Success(Box::new(sum)))
    }
    
    fn priority(&self) -> TaskPriority {
        TaskPriority::Normal
    }
    
    fn estimated_duration(&self) -> Duration {
        Duration::from_micros(self.work_amount as u64)
    }
    
    fn id(&self) -> TaskId {
        self.id
    }
}

fn scheduler_submit_benchmark(c: &mut Criterion) {
    let mut group = c.benchmark_group("scheduler_submit");
    
    for num_tasks in [10, 100, 1000] {
        group.bench_with_input(
            BenchmarkId::from_parameter(num_tasks),
            &num_tasks,
            |b, &num_tasks| {
                b.iter(|| {
                    let scheduler = WorkStealingScheduler::new(Some(4)).unwrap();
                    for i in 0..num_tasks {
                        let task = SimpleTask {
                            id: i as TaskId,
                            work_amount: 100,
                            result: std::sync::Arc::new(AtomicUsize::new(0)),
                        };
                        black_box(scheduler.submit(task).unwrap());
                    }
                    let _ = scheduler.shutdown(Some(Duration::from_secs(1)));
                });
            },
        );
    }
    
    group.finish();
}

fn scheduler_execution_benchmark(c: &mut Criterion) {
    c.bench_function("scheduler_execution", |b| {
        b.iter(|| {
            let scheduler = WorkStealingScheduler::new(Some(4)).unwrap();
            let result = std::sync::Arc::new(AtomicUsize::new(0));
            let task = SimpleTask {
                id: 1,
                work_amount: 1000,
                result: result.clone(),
            };
            let _task_id = scheduler.submit(task).unwrap();
            scheduler.wait_for_completion(Some(Duration::from_secs(5))).unwrap();
            black_box(result.load(Ordering::Relaxed));
            let _ = scheduler.shutdown(Some(Duration::from_secs(1)));
        })
    });
}

criterion_group!(benches, scheduler_submit_benchmark, scheduler_execution_benchmark);
criterion_main!(benches);

