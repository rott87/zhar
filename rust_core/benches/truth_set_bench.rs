//! Truth Set Benchmarks - Real-world performance tests
//!
//! This module provides "truth set" benchmarks - real-world test cases
//! that represent typical usage patterns and serve as performance baselines.
//!
//! These benchmarks are used to:
//! - Establish performance baselines
//! - Detect performance regressions
//! - Guide optimization efforts
//! - Validate PGO/LTO optimizations

use criterion::{black_box, criterion_group, criterion_main, Criterion, BenchmarkId};
use zhar_core::grammar::tokenizer::Tokenizer;
use zhar_core::grammar::parser::Parser;
use zhar_core::hot_paths_ffi::{FfiTokenizer, FfiParser, FfiOptimizer, FfiComputation};

/// Truth set: Small Bulgarian program (typical hello world)
fn truth_set_small_program() -> &'static str {
    r#"
печат("Здравей, ЖАР!")
нека x = 10
нека y = 20
нека z = x + y
печат(z)
"#
}

/// Truth set: Medium Bulgarian program (typical script)
fn truth_set_medium_program() -> &'static str {
    r#"
функция сума(а, б)
    връщай а + б
край

нека резултат = сума(10, 20)
печат(резултат)

докато резултат < 100
    резултат = резултат + 10
    печат(резултат)
край
"#
}

/// Truth set: Large Bulgarian program (typical application)
fn truth_set_large_program() -> &'static str {
    r#"
функция факториел(н)
    ако н <= 1
        връщай 1
    иначе
        връщай н * факториел(н - 1)
    край
край

функция фибоначи(н)
    ако н <= 1
        връщай н
    иначе
        връщай фибоначи(н - 1) + фибоначи(н - 2)
    край
край

нека числа = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
нека факториели = []

за число в числа
    нека факт = факториел(число)
    добави факт в факториели
    печат("Факториел от ", число, " е ", факт)
край

печат("Всички факториели: ", факториели)
"#
}

/// Benchmark: Tokenizer truth set
fn bench_tokenizer_truth_set(c: &mut Criterion) {
    let test_cases = vec![
        ("small", truth_set_small_program()),
        ("medium", truth_set_medium_program()),
        ("large", truth_set_large_program()),
    ];
    
    let mut group = c.benchmark_group("truth_set_tokenizer");
    group.sample_size(1000);
    
    for (name, source) in test_cases {
        group.bench_with_input(
            BenchmarkId::from_parameter(name),
            &source,
            |b, src| {
                b.iter(|| {
                    let mut tokenizer = Tokenizer::new(black_box(src));
                    black_box(tokenizer.tokenize().unwrap())
                })
            },
        );
    }
    
    group.finish();
}

/// Benchmark: Parser truth set
fn bench_parser_truth_set(c: &mut Criterion) {
    let test_cases = vec![
        ("small", truth_set_small_program()),
        ("medium", truth_set_medium_program()),
        ("large", truth_set_large_program()),
    ];
    
    let mut group = c.benchmark_group("truth_set_parser");
    group.sample_size(1000);
    
    for (name, source) in test_cases {
        // Tokenize first
        let mut tokenizer = Tokenizer::new(source);
        let tokens = tokenizer.tokenize().unwrap();
        
        group.bench_with_input(
            BenchmarkId::from_parameter(name),
            &tokens,
            |b, toks| {
                b.iter(|| {
                    let mut parser = Parser::new(black_box(toks));
                    black_box(parser.parse().unwrap())
                })
            },
        );
    }
    
    group.finish();
}

/// Benchmark: Full pipeline truth set (tokenize + parse)
fn bench_full_pipeline_truth_set(c: &mut Criterion) {
    let test_cases = vec![
        ("small", truth_set_small_program()),
        ("medium", truth_set_medium_program()),
        ("large", truth_set_large_program()),
    ];
    
    let mut group = c.benchmark_group("truth_set_full_pipeline");
    group.sample_size(500);
    
    for (name, source) in test_cases {
        group.bench_with_input(
            BenchmarkId::from_parameter(name),
            &source,
            |b, src| {
                b.iter(|| {
                    // Tokenize
                    let mut tokenizer = Tokenizer::new(black_box(src));
                    let tokens = tokenizer.tokenize().unwrap();
                    
                    // Parse
                    let mut parser = Parser::new(black_box(&tokens));
                    black_box(parser.parse().unwrap())
                })
            },
        );
    }
    
    group.finish();
}

/// Benchmark: FFI Tokenizer truth set
fn bench_ffi_tokenizer_truth_set(c: &mut Criterion) {
    let test_cases = vec![
        ("small", truth_set_small_program()),
        ("medium", truth_set_medium_program()),
        ("large", truth_set_large_program()),
    ];
    
    let mut group = c.benchmark_group("truth_set_ffi_tokenizer");
    group.sample_size(1000);
    
    for (name, source) in test_cases {
        let tokenizer = FfiTokenizer::new(source);
        
        group.bench_with_input(
            BenchmarkId::from_parameter(name),
            &tokenizer,
            |b, tok| {
                b.iter(|| {
                    pyo3::Python::with_gil(|py| {
                        black_box(tok.tokenize(py).unwrap())
                    })
                })
            },
        );
    }
    
    group.finish();
}

/// Benchmark: FFI Computation truth set
fn bench_ffi_computation_truth_set(c: &mut Criterion) {
    let test_cases = vec![
        ("small", truth_set_small_program()),
        ("medium", truth_set_medium_program()),
        ("large", truth_set_large_program()),
    ];
    
    let mut group = c.benchmark_group("truth_set_ffi_computation");
    group.sample_size(500);
    
    for (name, source) in test_cases {
        let mut computation = FfiComputation::new();
        
        group.bench_with_input(
            BenchmarkId::from_parameter(name),
            &source,
            |b, src| {
                b.iter(|| {
                    pyo3::Python::with_gil(|py| {
                        black_box(computation.execute(py, black_box(src)).unwrap())
                    })
                })
            },
        );
    }
    
    group.finish();
}

criterion_group!(
    truth_set_benches,
    bench_tokenizer_truth_set,
    bench_parser_truth_set,
    bench_full_pipeline_truth_set,
    bench_ffi_tokenizer_truth_set,
    bench_ffi_computation_truth_set
);
criterion_main!(truth_set_benches);

