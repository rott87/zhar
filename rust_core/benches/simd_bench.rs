use criterion::{black_box, criterion_group, criterion_main, Criterion, BenchmarkId};
use zhar_core::advanced_optimizations::AdvancedSIMD;

fn simd_vector_add_benchmark(c: &mut Criterion) {
    let simd = AdvancedSIMD::new();
    let sizes = vec![100, 1000, 10000, 100000];
    
    let mut group = c.benchmark_group("simd_vector_add");
    
    for size in sizes {
        let a: Vec<f64> = (0..size).map(|i| i as f64).collect();
        let rhs: Vec<f64> = (0..size).map(|i| (i * 2) as f64).collect();
        
        group.bench_with_input(
            BenchmarkId::from_parameter(size),
            &(a.clone(), rhs.clone()),
            |bench, (a, rhs)| {
                bench.iter(|| {
                    black_box(simd.vector_add_f64(black_box(a), black_box(rhs)))
                })
            },
        );
    }
    
    group.finish();
}

fn simd_dot_product_benchmark(c: &mut Criterion) {
    let simd = AdvancedSIMD::new();
    let sizes = vec![100, 1000, 10000];
    
    let mut group = c.benchmark_group("simd_dot_product");
    
    for size in sizes {
        let a: Vec<f64> = (0..size).map(|i| i as f64).collect();
        let rhs: Vec<f64> = (0..size).map(|i| (i * 2) as f64).collect();
        
        group.bench_with_input(
            BenchmarkId::from_parameter(size),
            &(a, rhs),
            |b, (a, rhs)| {
                b.iter(|| {
                    black_box(simd.dot_product_f64(black_box(a), black_box(rhs)))
                })
            },
        );
    }
    
    group.finish();
}

criterion_group!(benches, simd_vector_add_benchmark, simd_dot_product_benchmark);
criterion_main!(benches);

