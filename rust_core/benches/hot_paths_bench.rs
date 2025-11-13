// rust_core/benches/hot_paths_bench.rs

use criterion::{black_box, criterion_group, criterion_main, Criterion};

#[inline]
fn dot_naive(a: &[f64], rhs: &[f64]) -> f64 {
    // безопасно срещу различни дължини (в бенчовете обикновено са равни)
    a.iter().zip(rhs.iter()).map(|(x, y)| x * y).sum::<f64>()
}

fn bench_dot(c: &mut Criterion) {
    let n = 4096;
    let a = vec![1.0f64; n];
    let rhs = vec![2.0f64; n];

    c.bench_function("dot_naive_4096", |b| {
        b.iter(|| black_box(dot_naive(&a, &rhs)))
    });
}

// Ако по-късно искаш да бенчваш вътрешни алокатори/модули,
// направи тези API публични и добави отделен feature (напр. "internal-apis").
// Засега пазим бенча самодостатъчен, за да не вкарваме E0412/E0599 от private код.

criterion_group!(benches, bench_dot);
criterion_main!(benches);
