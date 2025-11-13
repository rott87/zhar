"""
Примери за използване на фронтенд/бекенд pipeline
"""

from .compiler import compile_to_typed_ir
from .typed_ir import TypedIR
from ..backend import compile_ir_to_bytecode, compile_ir_to_native, CompilationTarget


def example_simple_program():
    """Пример: проста програма с числа и операции."""
    source = """
нека x = 10
нека y = 20
нека z = x + y
печат z
"""
    
    # Фронтенд: source → типизиран IR
    typed_ir, errors = compile_to_typed_ir(source, strict_types=True)
    
    if errors:
        print(f"Грешки: {errors}")
        return
    
    print("✅ Успешна компилация до типизиран IR")
    print(f"Инструкции: {len(typed_ir.program.main_chunk)}")
    
    # Бекенд: типизиран IR → байткод
    bytecode = compile_ir_to_bytecode(typed_ir, optimize=True)
    print(f"✅ Успешна компилация до байткод")
    print(f"Инструкции: {len(bytecode.instrs)}")


def example_with_functions():
    """Пример: програма с функции."""
    source = """
функция удвои(х: число) -> число
    връщай х * 2
край

нека резултат = удвои(21)
печат резултат
"""
    
    # Фронтенд: source → типизиран IR
    typed_ir, errors = compile_to_typed_ir(source, strict_types=True)
    
    if errors:
        print(f"Грешки: {errors}")
        return
    
    print("✅ Успешна компилация до типизиран IR")
    print(f"Функции: {list(typed_ir.program.functions.keys())}")
    
    # Бекенд: типизиран IR → байткод
    bytecode = compile_ir_to_bytecode(typed_ir, optimize=True)
    print(f"✅ Успешна компилация до байткод")


def example_aot_compilation():
    """Пример: AOT компилация до native код."""
    source = """
нека x = 10
нека y = 20
нека z = x + y
печат z
"""
    
    # Фронтенд: source → типизиран IR
    typed_ir, errors = compile_to_typed_ir(source, strict_types=True)
    
    if errors:
        print(f"Грешки: {errors}")
        return
    
    # Бекенд: типизиран IR → native код
    target = CompilationTarget.native_so(
        output_path="example.so",
        optimize=True
    )
    
    try:
        native_code = compile_ir_to_native(typed_ir, target)
        print(f"✅ Успешна AOT компилация: {len(native_code)} bytes")
    except Exception as e:
        print(f"⚠️ AOT компилацията не е напълно имплементирана: {e}")


if __name__ == "__main__":
    print("=== Пример 1: Проста програма ===")
    example_simple_program()
    
    print("\n=== Пример 2: Програма с функции ===")
    example_with_functions()
    
    print("\n=== Пример 3: AOT компилация ===")
    example_aot_compilation()

