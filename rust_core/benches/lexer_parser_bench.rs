//! Lexer and Parser Benchmarks for Hot Paths - Phase 1
//!
//! Benchmarks for lexer and parser hot paths to measure performance
//! improvements from FFI optimizations.

use criterion::{black_box, criterion_group, criterion_main, Criterion, BenchmarkId};
use zhar_core::grammar::tokenizer::Tokenizer;
use zhar_core::grammar::parser::Parser;

/// Benchmark tokenization of Bulgarian code (hottest path)
fn bench_tokenize_bulgarian_code(c: &mut Criterion) {
    // Create test cases with synthetic data
    let small = "нека x = 10\nнека y = 20\nнека z = x + y";
    let medium = format!("{}\n", "нека x = 10\nнека y = 20\nнека z = x + y\nпечат(z)".repeat(10));
    let large = format!("{}\n", "нека x = 10\nнека y = 20\nнека z = x + y\nпечат(z)".repeat(100));
    
    let test_cases = vec![
        ("small", small.as_str()),
        ("medium", medium.as_str()),
        ("large", large.as_str()),
    ];
    
    let mut group = c.benchmark_group("hot_path_tokenize");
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

/// Benchmark tokenization of simple expressions (hottest path)
fn bench_tokenize_simple_expressions(c: &mut Criterion) {
    let expressions = vec![
        "x + y",
        "x * y + z",
        "ако x > 0 тогава y = 10 иначе y = 20",
        "функция тест(а, б) връщай а + б край",
    ];
    
    let mut group = c.benchmark_group("hot_path_tokenize_expressions");
    group.sample_size(1000);
    
    for expr in expressions {
        group.bench_with_input(
            BenchmarkId::from_parameter(expr),
            &expr,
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

/// Benchmark parsing of expressions (hottest path)
fn bench_parse_expressions(c: &mut Criterion) {
    // Create tokens for parsing
    let test_cases = vec![
        ("simple", "x + y"),
        ("complex", "x * y + z * w"),
        ("nested", "(x + y) * (z + w)"),
    ];
    
    let mut group = c.benchmark_group("hot_path_parse");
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

/// Benchmark full lex+parse pipeline (hottest path)
fn bench_lex_parse_pipeline(c: &mut Criterion) {
    let test_cases = vec![
        ("small", "нека x = 10 + 20"),
        ("medium", "нека x = 10\nнека y = 20\nнека z = x + y\nпечат(z)"),
        ("large", &format!("нека x = {}\nнека y = {}\nнека z = x + y", 
            "10".repeat(50), "20".repeat(50))),
    ];
    
    let mut group = c.benchmark_group("hot_path_lex_parse_pipeline");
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

/// Benchmark Bulgarian keywords lookup (hottest path)
fn bench_bulgarian_keywords(c: &mut Criterion) {
    use zhar_core::bulgarian_support::BulgarianKeywords;
    
    let keywords = BulgarianKeywords::new();
    let test_words = vec![
        "ако", "за", "докато", "функция", "връщай", "не", 
        "и", "или", "истина", "лъжа", "нека", "край",
    ];
    
    let mut group = c.benchmark_group("hot_path_bulgarian_keywords");
    group.sample_size(1000);
    
    for word in test_words {
        group.bench_with_input(
            BenchmarkId::from_parameter(word),
            &word,
            |b, w| {
                b.iter(|| {
                    black_box(keywords.is_keyword(black_box(w)))
                })
            },
        );
    }
    
    group.finish();
}

criterion_group!(
    lexer_parser_hot_paths,
    bench_tokenize_bulgarian_code,
    bench_tokenize_simple_expressions,
    bench_parse_expressions,
    bench_lex_parse_pipeline,
    bench_bulgarian_keywords
);
criterion_main!(lexer_parser_hot_paths);

