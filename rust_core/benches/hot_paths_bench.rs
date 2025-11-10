use criterion::{black_box, criterion_group, criterion_main, Criterion, BenchmarkId};
use zhar_core::advanced_optimizations::AdvancedSIMD;
use zhar_core::bulgarian_support::BulgarianKeywords;
use zhar_core::advanced_memory::AdvancedMemoryManager;

/// Benchmark SIMD vector addition (hottest path)
fn bench_simd_vector_add(c: &mut Criterion) {
    let simd = AdvancedSIMD::new();
    let sizes = vec![100, 1000, 10000, 100000];
    
    let mut group = c.benchmark_group("hot_path_simd_vector_add");
    group.sample_size(1000);
    
    for size in sizes {
        let a: Vec<f64> = (0..size).map(|i| i as f64).collect();
        let b: Vec<f64> = (0..size).map(|i| (i * 2) as f64).collect();
        
        group.bench_with_input(
            BenchmarkId::from_parameter(size),
            &(a.clone(), b.clone()),
            |b, (a, b)| {
                b.iter(|| {
                    black_box(simd.vector_add_f64(black_box(a), black_box(b)))
                })
            },
        );
    }
    
    group.finish();
}

/// Benchmark Bulgarian keywords lookup (hottest path)
fn bench_bulgarian_keywords(c: &mut Criterion) {
    let keywords = BulgarianKeywords::new();
    let test_words = vec!["ако", "за", "докато", "функция", "върни", "не"];
    
    let mut group = c.benchmark_group("hot_path_bulgarian_keywords");
    group.sample_size(1000);
    
    for word in test_words {
        group.bench_with_input(
            BenchmarkId::from_parameter(word),
            &word,
            |b, word| {
                b.iter(|| {
                    black_box(keywords.is_keyword(black_box(word)))
                })
            },
        );
    }
    
    group.finish();
}

/// Benchmark memory allocation (hottest path)
fn bench_memory_allocation(c: &mut Criterion) {
    let mut memory_manager = AdvancedMemoryManager::new();
    let sizes = vec![64, 256, 1024, 4096, 16384];
    
    let mut group = c.benchmark_group("hot_path_memory_allocation");
    group.sample_size(1000);
    
    for size in sizes {
        group.bench_with_input(
            BenchmarkId::from_parameter(size),
            &size,
            |b, size| {
                b.iter(|| {
                    let _ = black_box(memory_manager.allocate(*size));
                })
            },
        );
    }
    
    group.finish();
}

/// Benchmark SIMD dot product (hottest path)
fn bench_simd_dot_product(c: &mut Criterion) {
    let simd = AdvancedSIMD::new();
    let sizes = vec![100, 1000, 10000];
    
    let mut group = c.benchmark_group("hot_path_simd_dot_product");
    group.sample_size(1000);
    
    for size in sizes {
        let a: Vec<f64> = (0..size).map(|i| i as f64).collect();
        let b: Vec<f64> = (0..size).map(|i| (i * 2) as f64).collect();
        
        group.bench_with_input(
            BenchmarkId::from_parameter(size),
            &(a.clone(), b.clone()),
            |b, (a, b)| {
                b.iter(|| {
                    black_box(simd.dot_product_f64(black_box(a), black_box(b)))
                })
            },
        );
    }
    
    group.finish();
}

/// Benchmark Bulgarian keywords validation (hottest path)
fn bench_bulgarian_keywords_validation(c: &mut Criterion) {
    let keywords = BulgarianKeywords::new();
    let test_words = vec!["ако", "за", "докато", "функция", "върни", "не", "истина", "лъжа"];
    
    let mut group = c.benchmark_group("hot_path_bulgarian_keywords_validation");
    group.sample_size(1000);
    
    for word in test_words {
        group.bench_with_input(
            BenchmarkId::from_parameter(word),
            &word,
            |b, word| {
                b.iter(|| {
                    black_box(keywords.is_valid_identifier(black_box(word)))
                })
            },
        );
    }
    
    group.finish();
}

criterion_group!(
    hot_paths,
    bench_simd_vector_add,
    bench_simd_dot_product,
    bench_bulgarian_keywords,
    bench_bulgarian_keywords_validation,
    bench_memory_allocation
);
criterion_main!(hot_paths);

