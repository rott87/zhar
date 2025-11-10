use criterion::{black_box, criterion_group, criterion_main, Criterion, BenchmarkId};
use zhar_core::advanced_memory::{AdvancedMemoryManager, AllocationStrategy};

fn memory_allocation_benchmark(c: &mut Criterion) {
    let manager = AdvancedMemoryManager::new();
    let strategies = vec![
        AllocationStrategy::System,
        AllocationStrategy::Pool,
        AllocationStrategy::Bump,
    ];
    
    let mut group = c.benchmark_group("memory_allocation");
    
    for strategy in strategies {
        let strategy_name = format!("{:?}", strategy);
        group.bench_with_input(
            BenchmarkId::new("allocate_1024", &strategy_name),
            &strategy,
            |b, strategy| {
                b.iter(|| {
                    let ptr = manager.allocate(1024, 8, *strategy).unwrap();
                    black_box(ptr);
                })
            },
        );
    }
    
    group.finish();
}

fn memory_deallocation_benchmark(c: &mut Criterion) {
    let manager = AdvancedMemoryManager::new();
    
    c.bench_function("memory_deallocation", |b| {
        b.iter_custom(|iters| {
            let mut ptrs = Vec::new();
            for _ in 0..iters {
                let ptr = manager.allocate(1024, 8, AllocationStrategy::Pool).unwrap();
                ptrs.push(ptr);
            }
            
            let start = std::time::Instant::now();
            for ptr in ptrs {
                manager.deallocate(ptr, 1024, 8).unwrap();
            }
            start.elapsed()
        })
    });
}

fn memory_gc_benchmark(c: &mut Criterion) {
    let manager = AdvancedMemoryManager::new();
    
    c.bench_function("memory_gc", |b| {
        b.iter(|| {
            // Allocate some memory to trigger GC
            for _ in 0..100 {
                let ptr = manager.allocate(1024, 8, AllocationStrategy::Bump).unwrap();
                black_box(ptr);
            }
            manager.force_gc();
        })
    });
}

criterion_group!(benches, memory_allocation_benchmark, memory_deallocation_benchmark, memory_gc_benchmark);
criterion_main!(benches);

