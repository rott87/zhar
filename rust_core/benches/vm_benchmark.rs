//! VM Benchmark Suite за профилиране и оптимизация
//!
//! Този benchmark suite позволява:
//! - Измерване на производителността на VM
//! - Идентифициране на горещи места
//! - Сравнение преди/след оптимизации

use criterion::{black_box, criterion_group, criterion_main, Criterion, BenchmarkId};
use zhar_core::vm::{ZharVM, VMConfig};
use zhar_core::compact_bytecode::{BytecodeBuffer, CompactInstruction};
use zhar_core::instruction::Opcode;
use std::time::Instant;

/// Генерира тестов bytecode за benchmark
fn generate_test_bytecode(size: usize) -> Vec<u8> {
    use zhar_core::compact_bytecode::CompactInstruction;
    
    let mut buffer = BytecodeBuffer::with_capacity(size);
    
    // Генерираме проста програма: LoadConst -> BinaryAdd -> Return
    for i in 0..size {
        buffer.push(CompactInstruction::new(Opcode::LoadConst, i as u32));
        if i > 0 {
            buffer.push(CompactInstruction::new_no_arg(Opcode::BinaryAdd));
        }
    }
    buffer.push(CompactInstruction::new_no_arg(Opcode::Return));
    
    buffer.as_bytes().to_vec()
}

/// Benchmark на VM execute
fn bench_vm_execute(c: &mut Criterion) {
    let config = VMConfig::default();
    let mut vm = ZharVM::new(config);
    
    let bytecode_sizes = vec![10, 100, 1000, 10000];
    
    let mut group = c.benchmark_group("vm_execute");
    group.sample_size(100);
    
    for size in bytecode_sizes {
        let bytecode = generate_test_bytecode(size);
        
        group.bench_with_input(
            BenchmarkId::from_parameter(size),
            &bytecode,
            |b, bytecode| {
                b.iter(|| {
                    let mut vm = ZharVM::new(VMConfig::default());
                    vm.execute(black_box(bytecode)).unwrap();
                });
            },
        );
    }
    
    group.finish();
}

/// Benchmark на bytecode декодиране
fn bench_bytecode_decode(c: &mut Criterion) {
    use zhar_core::compact_bytecode::{BytecodeReader, CompactInstruction};
    
    let bytecode = generate_test_bytecode(1000);
    
    c.bench_function("bytecode_decode", |b| {
        b.iter(|| {
            let mut reader = BytecodeReader::new(black_box(&bytecode));
            while let Some(_instr) = reader.next() {
                // Декодираме всички инструкции
            }
        });
    });
}

/// Benchmark на LoadConst операция (горещ път)
fn bench_load_const(c: &mut Criterion) {
    let config = VMConfig::default();
    
    // Създаваме bytecode с константи
    // За сега използваме индекси, които ще бъдат валидни
    
    // За benchmark използваме малък bytecode
    let bytecode = generate_test_bytecode(10);
    
    c.bench_function("load_const", |b| {
        b.iter(|| {
            let mut vm = ZharVM::new(config.clone());
            vm.execute(black_box(&bytecode)).unwrap();
        });
    });
}

/// Benchmark на BinaryAdd операция (горещ път)
fn bench_binary_add(c: &mut Criterion) {
    let config = VMConfig::default();
    
    // Генерираме bytecode с операции
    let bytecode = {
        let mut buffer = BytecodeBuffer::new();
        // LoadConst операции
        for i in 0..10 {
            buffer.push(CompactInstruction::new(Opcode::LoadConst, i as u32));
        }
        // BinaryAdd операции
        for _ in 0..9 {
            buffer.push(CompactInstruction::new_no_arg(Opcode::BinaryAdd));
        }
        buffer.as_bytes().to_vec()
    };
    
    c.bench_function("binary_add", |b| {
        b.iter(|| {
            let mut vm = ZharVM::new(config.clone());
            vm.execute(black_box(&bytecode)).unwrap();
        });
    });
}

/// Benchmark на globals lookup (с FxHashMap)
fn bench_globals_lookup(c: &mut Criterion) {
    use rustc_hash::FxHashMap;
    use zhar_core::types::ZharValue;
    
    let mut globals = FxHashMap::default();
    for i in 0..100 {
        globals.insert(format!("var_{}", i), ZharValue::Int(i as i64));
    }
    
    c.bench_function("globals_lookup", |b| {
        b.iter(|| {
            for i in 0..100 {
                let _ = globals.get(&format!("var_{}", i));
            }
        });
    });
}

/// Benchmark на frame operations
fn bench_frame_operations(c: &mut Criterion) {
    use zhar_core::frame_internal::Frame;
    use rustc_hash::FxHashMap;
    use zhar_core::types::ZharValue;
    
    let bytecode = generate_test_bytecode(100);
    let locals = FxHashMap::default();
    let mut frame = Frame::new(bytecode, locals);
    
    c.bench_function("frame_decode_next", |b| {
        b.iter(|| {
            let mut frame = frame.clone();
            while let Some(_instr) = frame.decode_next() {
                // Декодираме всички инструкции
            }
        });
    });
}

criterion_group!(
    benches,
    bench_vm_execute,
    bench_bytecode_decode,
    bench_load_const,
    bench_binary_add,
    bench_globals_lookup,
    bench_frame_operations
);
criterion_main!(benches);

