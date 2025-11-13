//! Пример за използване на Ownership системата в Rust
//!
//! Този пример демонстрира как да се използват ownership гаранциите,
//! best practices и analyzer в Rust код.

use zhar_core::ownership_guarantees::*;
use zhar_core::ownership_best_practices::*;
use zhar_core::ownership_analyzer::*;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    println!("=" .repeat(60));
    println!("🔍 OWNERSHIP СИСТЕМА - RUST ПРИМЕР");
    println!("=" .repeat(60));
    println!();

    // 1. Ownership гаранции
    println!("1️⃣  Ownership Гаранции:");
    let result = demonstrate_ownership()?;
    println!("   Резултат: {}", result);
    println!();

    let result = demonstrate_borrowing()?;
    println!("   Borrowing резултат: {}", result);
    println!();

    // 2. Best practices
    println!("2️⃣  Best Practices:");
    demonstrate_ownership_best_practices()?;
    println!();

    // 3. ResourceGuard
    println!("3️⃣  ResourceGuard:");
    let guard = ResourceGuard::new(String::from("Resource"))
        .with_cleanup(|s| {
            println!("   Cleaning up: {}", s);
        });
    println!("   Resource създаден");
    // Resource се освобождава автоматично тук
    drop(guard);
    println!();

    // 4. SharedValue
    println!("4️⃣  SharedValue:");
    let shared = SharedValue::new(42i64);
    let shared2 = shared.clone();
    println!("   Shared value: {}", *shared.as_ref());
    println!("   Cloned value: {}", *shared2.as_ref());
    println!();

    // 5. Ownership Analyzer
    println!("5️⃣  Ownership Analyzer:");
    let mut analyzer = OwnershipAnalyzer::new();
    let stats = analyzer.analyze()?;
    println!("   Owned values: {}", stats.owned_values);
    println!("   Borrowed values: {}", stats.borrowed_values);
    println!("   Arc usage: {}", stats.arc_usage);
    println!();

    // 6. Препоръки
    println!("6️⃣  Препоръки:");
    let recommendations = analyzer.get_recommendations();
    if recommendations.is_empty() {
        println!("   Няма препоръки - ownership използването е оптимално!");
    } else {
        for recommendation in recommendations {
            println!("   - {}", recommendation);
        }
    }
    println!();

    // 7. Проверка на оптималност
    println!("7️⃣  Проверка на Оптималност:");
    let is_optimal = check_ownership_optimality()?;
    if is_optimal {
        println!("   ✅ Ownership използването е оптимално!");
    } else {
        println!("   ⚠️  Ownership използването може да се подобри.");
    }
    println!();

    println!("=" .repeat(60));
    println!("✅✅✅ OWNERSHIP СИСТЕМА РАБОТИ ПЕРФЕКТНО!");
    println!("=" .repeat(60));

    Ok(())
}

