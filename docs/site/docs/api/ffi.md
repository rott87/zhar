# FFI API

Foreign Function Interface за интеграция с други езици.

## Python Bridge

```zhar
импортирай python от мостове

нека np = python.импортирай("numpy")
нека масив = np.array([1, 2, 3])
```

## Rust Bridge

```zhar
импортирай rust от мостове

нека lib = rust.зареди("./libextension.so")
нека резултат = lib.fast_function(42)
```

## C FFI

```zhar
импортирай c от мостове

нека lib = c.зареди("./libmath.so")
нека sin_val = lib.sin(3.14159)
```

