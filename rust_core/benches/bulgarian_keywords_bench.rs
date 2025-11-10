use criterion::{black_box, criterion_group, criterion_main, Criterion};
use zhar_core::bulgarian_support::BulgarianKeywords;

fn keyword_lookup_benchmark(c: &mut Criterion) {
    let keywords = BulgarianKeywords::new();
    let test_words = vec!["ако", "иначе", "за", "функция", "връщай", "край"];
    
    c.bench_function("keyword_lookup", |b| {
        b.iter(|| {
            for word in &test_words {
                black_box(keywords.is_keyword(black_box(word)));
            }
        })
    });
}

fn keyword_translation_benchmark(c: &mut Criterion) {
    let keywords = BulgarianKeywords::new();
    let test_words = vec!["ако", "иначе", "за", "функция", "връщай", "край"];
    
    c.bench_function("keyword_translation", |b| {
        b.iter(|| {
            for word in &test_words {
                black_box(keywords.get_keyword_token(black_box(word)));
            }
        })
    });
}

fn keyword_validation_benchmark(c: &mut Criterion) {
    let keywords = BulgarianKeywords::new();
    let test_identifiers = vec![
        "променлива_име",
        "функция_123",
        "клас_име",
        "невалиден_идентификатор",
    ];
    
    c.bench_function("keyword_validation", |b| {
        b.iter(|| {
            for identifier in &test_identifiers {
                black_box(keywords.is_valid_identifier(black_box(identifier)));
            }
        })
    });
}

criterion_group!(benches, keyword_lookup_benchmark, keyword_translation_benchmark, keyword_validation_benchmark);
criterion_main!(benches);

