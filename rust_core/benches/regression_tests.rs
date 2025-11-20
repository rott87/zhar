//! Регресионни тестове с логване на времена
//!
//! Този benchmark suite позволява:
//! - Сравнение преди/след оптимизации
//! - Логване на времена за всяка операция
//! - Детектиране на регресии

use criterion::{black_box, criterion_group, criterion_main, Criterion};
use zhar_core::vm::{ZharVM, VMConfig};
use zhar_core::compact_bytecode::{BytecodeBuffer, CompactInstruction};
use zhar_core::instruction::Opcode;
use std::time::Instant;
use std::fs::OpenOptions;
use std::io::Write;

/// Логва резултатите от benchmark в CSV файл
fn log_benchmark_result(name: &str, duration_ns: u64) {
    let timestamp = chrono::Utc::now().to_rfc3339();
    let mut file = OpenOptions::new()
        .create(true)
        .append(true)
        .open("benchmark_results.csv")
        .unwrap();
    
    writeln!(file, "{},{},{}", timestamp, name, duration_ns).unwrap();
}

/// Benchmark на основните VM операции с логване
fn bench_vm_operations_with_logging(c: &mut Criterion) {
    let config = VMConfig::default();
    
    // Инициализиране на CSV файл
    let mut file = OpenOptions::new()
        .create(true)
        .write(true)
        .truncate(false)
        .open("benchmark_results.csv")
        .unwrap();
    writeln!(file, "timestamp,operation,duration_ns").unwrap();
    
    // Test 1: LoadConst
    c.bench_function("regression_load_const", |b| {
        let bytecode = {
            let mut buffer = BytecodeBuffer::new();
            buffer.push(CompactInstruction::new(Opcode::LoadConst, 0));
            buffer.as_bytes().to_vec()
        };
        
        b.iter_custom(|iters| {
            let start = Instant::now();
            for _ in 0..iters {
                let mut vm = ZharVM::new(config.clone());
                vm.execute(black_box(&bytecode)).unwrap();
            }
            let duration = start.elapsed();
            log_benchmark_result("load_const", duration.as_nanos() as u64 / iters);
            duration
        });
    });
    
    // Test 2: BinaryAdd
    c.bench_function("regression_binary_add", |b| {
        let bytecode = {
            let mut buffer = BytecodeBuffer::new();
            buffer.push(CompactInstruction::new(Opcode::LoadConst, 0));
            buffer.push(CompactInstruction::new(Opcode::LoadConst, 1));
            buffer.push(CompactInstruction::new_no_arg(Opcode::BinaryAdd));
            buffer.as_bytes().to_vec()
        };
        
        b.iter_custom(|iters| {
            let start = Instant::now();
            for _ in 0..iters {
                let mut vm = ZharVM::new(config.clone());
                vm.execute(black_box(&bytecode)).unwrap();
            }
            let duration = start.elapsed();
            log_benchmark_result("binary_add", duration.as_nanos() as u64 / iters);
            duration
        });
    });
    
    // Test 3: Globals lookup (за сега пропускаме, тъй като изисква setup на constants)
    // Ще се добави когато има публичен API за това
}

/// Сравнява резултатите с baseline
fn compare_with_baseline() {
    // Това ще се използва за сравнение преди/след оптимизации
    // Baseline данните се записват в benchmark_results.csv
    println!("Baseline comparison not implemented yet");
}

criterion_group!(benches, bench_vm_operations_with_logging);
criterion_main!(benches);

