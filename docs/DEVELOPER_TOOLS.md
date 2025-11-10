# Developer Tools for ЖАР

This document describes the developer tools available for ЖАР.

## Language Server Protocol (LSP)

### Overview

The ЖАР Language Server provides:
- Code completion
- Hover information
- Diagnostics
- Go to definition
- Symbol search

### Installation

```bash
cd lsp
cargo build --release
```

### Usage

The LSP server can be used with any LSP-compatible editor (VS Code, Vim, Emacs, etc.).

#### VS Code

1. Install the ЖАР extension (when available)
2. The LSP server will start automatically

#### Vim/Neovim

```vim
" Use with nvim-lspconfig
require('lspconfig').zhar_lsp.setup({
    cmd = {'zhar_lsp'},
    filetypes = {'zhar'},
})
```

### Features

- **Code Completion**: Auto-complete keywords, functions, and variables
- **Hover**: Show information about symbols on hover
- **Diagnostics**: Real-time error checking
- **Go to Definition**: Jump to symbol definitions
- **Symbol Search**: Find symbols in workspace

## Playground

### Overview

The ЖАР Playground is an online editor and execution environment.

### Features

- **Code Editor**: Syntax-highlighted editor
- **Code Execution**: Run ЖАР code in the browser
- **Code Formatting**: Format code with one click
- **Code Sharing**: Share code with shareable links
- **Examples**: Pre-built code examples

### Usage

```bash
cd playground
pip install flask flask-cors
python server.py
```

Then open `http://localhost:8080` in your browser.

### API

#### Run Code

```bash
POST /api/run
Content-Type: application/json

{
  "code": "печат \"Здравей, свят!\""
}
```

#### Format Code

```bash
POST /api/format
Content-Type: application/json

{
  "code": "нека x=10"
}
```

#### Share Code

```bash
POST /api/share
Content-Type: application/json

{
  "code": "печат \"Здравей, свят!\""
}
```

## ZPM Registry

### Overview

The ZPM Registry is a package registry for ЖАР packages.

### Features

- **Package Publishing**: Publish packages to the registry
- **Package Search**: Search for packages
- **Package Metadata**: Get package information
- **Package Downloads**: Download packages

### Usage

```bash
cd zpm
pip install flask flask-cors
python registry.py
```

### API

#### List Packages

```bash
GET /api/packages
```

#### Get Package

```bash
GET /api/packages/<name>
```

#### Search Packages

```bash
GET /api/search?q=<query>
```

#### Publish Package

```bash
POST /api/publish
Content-Type: application/json

{
  "name": "my-package",
  "version": "1.0.0",
  "code": "..."
}
```

#### Download Package

```bash
GET /api/packages/<name>/<version>/download
```

## Publishing Backend

### Overview

The Publishing Backend allows publishing Rust grammar modules as:
- Python extensions (via PyO3/maturin)
- C libraries (via cbindgen)
- Standalone binaries

### Usage

```rust
use zhar_core::grammar::publish::{PublishConfig, PublishFormat, PublishBackend};

let config = PublishConfig::new("dist")
    .with_format(PublishFormat::Python)
    .with_format(PublishFormat::CLibrary)
    .with_feature("python-bindings")
    .with_release(true);

let backend = PublishBackend::new(config);
let outputs = backend.publish()?;
```

### Formats

- **Python**: Builds Python wheel (.whl) using maturin
- **C Library**: Builds static/dynamic library with C headers
- **Binary**: Builds standalone executable

## Type System v3

### Overview

Type System v3 provides:
- Type unification and inference
- Generics, union, and option types
- Semantic checking
- Type annotations and constraints

### Usage

```rust
use zhar_core::grammar::types::{TypeChecker, Type, TypeEnv};

let mut checker = TypeChecker::new(true); // strict mode
let ty = checker.infer_type(&ast_node)?;
```

### Features

- **Type Unification**: Unify types in expressions
- **Type Inference**: Automatically infer types
- **Generics**: Parameterized types
- **Union/Option**: Union and option types
- **Strict Mode**: Strict type checking

## Integration

### CI/CD

All developer tools are integrated into CI/CD:

- **LSP**: Tests run in CI
- **Playground**: Deployed automatically
- **ZPM Registry**: Available in CI
- **Publishing Backend**: Used for releases

### Documentation

- **LSP**: See `lsp/README.md`
- **Playground**: See `playground/README.md`
- **ZPM Registry**: See `zpm/README.md`
- **Publishing Backend**: See `rust_core/src/grammar/publish.rs`

