#!/usr/bin/env python3
"""
Example: Using ЖАР from Python (CFFI)
See bindings/python/README.md for full implementation
"""

# This is a simplified example
# Full implementation would use CFFI or pybind11

try:
    import zhar_core

    # Compile and execute
    source = """
    нека x = 10
    нека y = 20
    печат x + y
    """

    program = zhar_core.compile(source)  # type: ignore[attr-defined]
    program.execute()

    # Serialize
    binary = program.serialize()
    print(f"Serialized size: {len(binary)} bytes")

    # Version
    print(f"Version: {zhar_core.version()}")

except zhar_core.ZharError as e:  # type: ignore[attr-defined]
    print(f"Error: {e.message} at {e.start_line}:{e.start_col}")
except Exception as e:
    print(f"Error: {e}")
