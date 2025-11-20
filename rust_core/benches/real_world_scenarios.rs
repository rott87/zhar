//! Реални сценарии за профилиране
//!
//! Този benchmark suite съдържа реални ЖАР програми за профилиране
//! и идентифициране на горещи места

use criterion::{black_box, criterion_group, criterion_main, Criterion, BenchmarkId};
use zhar_core::vm::{ZharVM, VMConfig};
use zhar_core::compact_bytecode::{BytecodeBuffer, CompactInstruction};
use zhar_core::instruction::Opcode;

/// Генерира bytecode за Fibonacci програма
fn generate_fibonacci_bytecode(n: u32) -> Vec<u8> {
    let mut buffer = BytecodeBuffer::with_capacity(100);
    
    // Проста Fibonacci имплементация
    // За сега генерираме bytecode за изчисление на fib(n)
    // В реална имплементация това би било компилирано от ЖАР код
    
    // Load constants
    for i in 0..=n {
        buffer.push(CompactInstruction::new(Opcode::LoadConst, i as u32));
    }
    
    // Fibonacci изчисление (опростено)
    buffer.push(CompactInstruction::new_no_arg(Opcode::BinaryAdd));
    buffer.push(CompactInstruction::new_no_arg(Opcode::Return));
    
    buffer.as_bytes().to_vec()
}

/// Генерира bytecode за сортиране на списък
fn generate_sort_bytecode(size: usize) -> Vec<u8> {
    let mut buffer = BytecodeBuffer::with_capacity(size * 10);
    
    // Генериране на списък
    buffer.push(CompactInstruction::new(Opcode::BuildList, size as u32));
    
    // Зареждане на елементи
    for i in 0..size {
        buffer.push(CompactInstruction::new(Opcode::LoadConst, i as u32));
    }
    
    // Сортиране (опростено - само сравнения)
    for _ in 0..size {
        buffer.push(CompactInstruction::new(Opcode::CompareOp, 2)); // Less than
    }
    
    buffer.push(CompactInstruction::new_no_arg(Opcode::Return));
    
    buffer.as_bytes().to_vec()
}

/// Генерира bytecode за математически изчисления
fn generate_math_bytecode(iterations: usize) -> Vec<u8> {
    let mut buffer = BytecodeBuffer::with_capacity(iterations * 5);
    
    // Load initial values
    buffer.push(CompactInstruction::new(Opcode::LoadConst, 0)); // 0
    buffer.push(CompactInstruction::new(Opcode::LoadConst, 1)); // 1
    
    // Loop: add, multiply, etc.
    for _ in 0..iterations {
        buffer.push(CompactInstruction::new_no_arg(Opcode::BinaryAdd));
        buffer.push(CompactInstruction::new_no_arg(Opcode::BinaryMul));
    }
    
    buffer.push(CompactInstruction::new_no_arg(Opcode::Return));
    
    buffer.as_bytes().to_vec()
}

/// Benchmark на Fibonacci програма
fn bench_fibonacci(c: &mut Criterion) {
    let config = VMConfig::default();
    
    let sizes = vec![10, 20, 30];
    
    let mut group = c.benchmark_group("real_world_fibonacci");
    group.sample_size(50);
    
    for size in sizes {
        let bytecode = generate_fibonacci_bytecode(size);
        
        group.bench_with_input(
            BenchmarkId::from_parameter(size),
            &bytecode,
            |b, bytecode| {
                b.iter(|| {
                    let mut vm = ZharVM::new(config.clone());
                    vm.execute(black_box(bytecode)).unwrap();
                });
            },
        );
    }
    
    group.finish();
}

/// Benchmark на сортиране
fn bench_sorting(c: &mut Criterion) {
    let config = VMConfig::default();
    
    let sizes = vec![10, 50, 100];
    
    let mut group = c.benchmark_group("real_world_sorting");
    group.sample_size(50);
    
    for size in sizes {
        let bytecode = generate_sort_bytecode(size);
        
        group.bench_with_input(
            BenchmarkId::from_parameter(size),
            &bytecode,
            |b, bytecode| {
                b.iter(|| {
                    let mut vm = ZharVM::new(config.clone());
                    vm.execute(black_box(bytecode)).unwrap();
                });
            },
        );
    }
    
    group.finish();
}

/// Benchmark на математически изчисления
fn bench_math_computations(c: &mut Criterion) {
    let config = VMConfig::default();
    
    let iterations = vec![100, 500, 1000];
    
    let mut group = c.benchmark_group("real_world_math");
    group.sample_size(50);
    
    for iter in iterations {
        let bytecode = generate_math_bytecode(iter);
        
        group.bench_with_input(
            BenchmarkId::from_parameter(iter),
            &bytecode,
            |b, bytecode| {
                b.iter(|| {
                    let mut vm = ZharVM::new(config.clone());
                    vm.execute(black_box(bytecode)).unwrap();
                });
            },
        );
    }
    
    group.finish();
}

/// Benchmark на голяма програма (комбинация от операции)
fn bench_large_program(c: &mut Criterion) {
    let config = VMConfig::default();
    
    // Генерираме голяма програма с множество операции
    let bytecode = {
        let mut buffer = BytecodeBuffer::with_capacity(10000);
        
        // Множество LoadConst операции
        for i in 0..1000 {
            buffer.push(CompactInstruction::new(Opcode::LoadConst, i as u32));
        }
        
        // Множество BinaryAdd операции
        for _ in 0..500 {
            buffer.push(CompactInstruction::new_no_arg(Opcode::BinaryAdd));
        }
        
        // Множество BinaryMul операции
        for _ in 0..500 {
            buffer.push(CompactInstruction::new_no_arg(Opcode::BinaryMul));
        }
        
        buffer.push(CompactInstruction::new_no_arg(Opcode::Return));
        buffer.as_bytes().to_vec()
    };
    
    c.bench_function("real_world_large_program", |b| {
        b.iter(|| {
            let mut vm = ZharVM::new(config.clone());
            vm.execute(black_box(&bytecode)).unwrap();
        });
    });
}

criterion_group!(
    benches,
    bench_fibonacci,
    bench_sorting,
    bench_math_computations,
    bench_large_program
);
criterion_main!(benches);

