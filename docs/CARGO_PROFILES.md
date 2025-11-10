# Cargo Profiles Matrix

This document describes the cargo profiles configuration for different build targets and optimization levels.

## Profile Matrix

| Profile | opt-level | lto | panic | target-cpu | codegen-units | strip | Use Case |
|---------|-----------|-----|-------|------------|---------------|-------|----------|
| dev | 0 | false | unwind | generic | 256 | false | Development |
| release | 3 | thin | abort | native | 1 | symbols | Production |
| release-lto | 3 | fat | abort | native | 1 | true | Maximum optimization |
| release-size | z | thin | abort | generic | 1 | true | Size optimization |
| release-debug | 3 | thin | unwind | native | 1 | false | Production with debug info |

## Profile Configuration

### Dev Profile

```toml
[profile.dev]
opt-level = 0
lto = false
panic = "unwind"
codegen-units = 256
debug = true
strip = false
```

**Use Case**: Development and debugging
- Fast compilation
- Debug symbols
- No optimization
- Panic unwinding for better error messages

### Release Profile

```toml
[profile.release]
opt-level = 3
lto = "thin"
panic = "abort"
target-cpu = "native"
codegen-units = 1
debug = false
strip = "symbols"
```

**Use Case**: Production builds
- Maximum performance
- Thin LTO for faster linking
- Panic abort for smaller binary
- Native CPU optimizations
- Single codegen unit for better optimization

### Release LTO Profile

```toml
[profile.release-lto]
inherits = "release"
lto = "fat"
strip = true
```

**Use Case**: Maximum optimization
- Fat LTO for best performance
- Stripped binary for smallest size
- Longer compilation time

### Release Size Profile

```toml
[profile.release-size]
inherits = "release"
opt-level = "z"
target-cpu = "generic"
strip = true
```

**Use Case**: Size-optimized builds
- Size optimization (opt-level = "z")
- Generic CPU for portability
- Stripped binary

### Release Debug Profile

```toml
[profile.release-debug]
inherits = "release"
panic = "unwind"
strip = false
debug = true
```

**Use Case**: Production with debug info
- Optimized code
- Debug symbols for profiling
- Panic unwinding for better error messages

## Target CPU Options

| Option | Description | Use Case |
|--------|-------------|----------|
| generic | Generic CPU | Maximum portability |
| native | Host CPU | Best performance on build machine |
| x86-64 | x86-64 CPU | x86-64 specific optimizations |
| armv7 | ARMv7 CPU | ARMv7 specific optimizations |
| aarch64 | ARM64 CPU | ARM64 specific optimizations |

## LTO Options

| Option | Description | Compilation Time | Performance | Binary Size |
|--------|-------------|------------------|-------------|-------------|
| false | No LTO | Fast | Good | Larger |
| thin | Thin LTO | Medium | Better | Smaller |
| fat | Fat LTO | Slow | Best | Smallest |

## Panic Options

| Option | Description | Binary Size | Error Messages |
|--------|-------------|-------------|----------------|
| unwind | Panic unwinding | Larger | Better |
| abort | Panic abort | Smaller | Worse |

## Build Commands

### Development Build

```bash
cargo build
```

### Release Build

```bash
cargo build --release
```

### Release LTO Build

```bash
cargo build --profile release-lto
```

### Release Size Build

```bash
cargo build --profile release-size
```

### Release Debug Build

```bash
cargo build --profile release-debug
```

## CI Integration

### GitHub Actions

```yaml
- name: Build Rust Core
  run: |
    cargo build --release --target x86_64-unknown-linux-gnu
    cargo build --profile release-lto --target x86_64-unknown-linux-gnu
```

### Benchmarks

```yaml
- name: Run Criterion Benchmarks
  run: |
    cargo bench --release
```

## Performance Considerations

1. **Development**: Use `dev` profile for fast iteration
2. **Production**: Use `release` profile for best performance
3. **Maximum Optimization**: Use `release-lto` profile for best performance (longer compile time)
4. **Size Optimization**: Use `release-size` profile for smallest binary
5. **Debugging**: Use `release-debug` profile for production with debug info

## Best Practices

1. **Always use `release` profile for production builds**
2. **Use `thin` LTO for balance between performance and compile time**
3. **Use `fat` LTO for maximum optimization (CI only)**
4. **Use `native` CPU for best performance on target machine**
5. **Use `generic` CPU for maximum portability**
6. **Use `panic = "abort"` for smaller binaries**
7. **Use `panic = "unwind"` for better error messages**
8. **Use `strip = true` for smallest binaries**
9. **Use `strip = "symbols"` for production with some debug info**

