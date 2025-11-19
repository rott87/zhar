# ZPM (ЖАР Package Manager) Specification v1

## Overview

ZPM is the package manager for the ЖАР programming language. It provides:
- Manifest specification (zpm.toml)
- Semver versioning
- Vendor cache with signatures and hashes
- Commands: init, add, update, lock, vendor
- Integration with std/zharlibs distinction

## Manifest Specification

### zpm.toml

```toml
[package]
name = "my-package"
version = "1.0.0"
description = "Example package"
authors = ["Author Name <author@example.com>"]
license = "MIT"
repository = "https://github.com/example/my-package"

[dependencies]
# Standard library packages (std/)
std-math = "1.0.0"
std-io = "1.0.0"

# Vendor packages (zharlibs/)
my-lib = { version = "1.0.0", source = "zharlibs" }
other-lib = { version = "2.0.0", source = "zharlibs" }

# External packages
external-lib = { version = "1.0.0", source = "registry", registry = "https://registry.zhar.bg" }

[dev-dependencies]
test-lib = "1.0.0"

[build-dependencies]
build-tool = "1.0.0"

[zpm]
vendor_cache = ".zpm/vendor"
lock_file = "zpm.lock"
signatures_enabled = true
hashes_enabled = true

[zpm.sources]
std = { path = "std", type = "std" }
zharlibs = { path = "zharlibs", type = "vendor" }
registry = { url = "https://registry.zhar.bg", type = "registry" }
```

## Semver

ZPM uses Semantic Versioning (Semver) 2.0.0:

- **MAJOR**: Incompatible API changes
- **MINOR**: Backwards-compatible functionality
- **PATCH**: Backwards-compatible bug fixes

Format: `MAJOR.MINOR.PATCH`

Examples:
- `1.0.0` - Initial release
- `1.1.0` - New features, backwards compatible
- `1.1.1` - Bug fixes
- `2.0.0` - Breaking changes

## Vendor Cache

### Structure

```
.zpm/
├── vendor/
│   ├── {name}-{version}/
│   │   └── ...
│   ├── metadata.json
│   ├── signatures.sig
│   └── hashes.sha256
└── zpm.lock
```

### Metadata

```json
{
  "packages": {
    "package-name": {
      "name": "package-name",
      "version": "1.0.0",
      "source": "std|zharlibs|registry",
      "path": "..."
    }
  },
  "signatures": {
    "package-name": "base64-encoded-signature"
  },
  "hashes": {
    "package-name": "sha256-hash"
  }
}
```

## Signatures

- **Algorithm**: ed25519
- **Format**: base64
- **Verification**: Required for all packages
- **Location**: `.zpm/vendor/signatures.sig`

## Hashes

- **Algorithm**: SHA256
- **Format**: hex
- **Verification**: Required for all packages
- **Location**: `.zpm/vendor/hashes.sha256`

## Commands

### init

Initialize a new package.

```bash
zpm init <name> [--version <version>] [--description <description>]
```

### add

Add a dependency.

```bash
zpm add <package> [--version <version>] [--source <source>]
```

Sources:
- `std` - Standard library
- `zharlibs` - Vendor packages
- `registry` - External registry

### update

Update dependencies.

```bash
zpm update [<package>]
```

### lock

Generate lock file.

```bash
zpm lock
```

### vendor

Vendor dependencies.

```bash
zpm vendor
```

## std/zharlibs Distinction

### std (Standard Library)

- **Location**: `std/`
- **Type**: `std`
- **Purpose**: Core standard library modules
- **Examples**: `std/math`, `std/io`, `std/async`

### zharlibs (Vendor Packages)

- **Location**: `zharlibs/`
- **Type**: `vendor`
- **Purpose**: Third-party vendor packages
- **Examples**: `zharlibs/my-lib`, `zharlibs/other-lib`

### zpm vendor (Vendor Cache)

- **Location**: `.zpm/vendor/`
- **Type**: `vendor`
- **Purpose**: Cached vendor packages with signatures and hashes
- **Examples**: `.zpm/vendor/my-lib-1.0.0/`

## Loader Order

The module loader resolves packages in the following order:

1. **cwd** - Current working directory
2. **std** - Standard library
3. **zharlibs** - Vendor packages
4. **zpm vendor** - ZPM vendor cache

## Integration

### std_loader_v1.py

The `std_loader_v1.py` module integrates with ZPM:

```python
from core.std_loader_v1 import StdLoaderV1

loader = StdLoaderV1()
# Automatically resolves packages from:
# 1. cwd
# 2. std
# 3. zharlibs
# 4. .zpm/vendor
```

## Best Practices

1. **Use `std` for core standard library modules**
2. **Use `zharlibs` for third-party vendor packages**
3. **Use `zpm vendor` for cached packages with signatures**
4. **Always verify signatures and hashes**
5. **Use lock files for reproducible builds**
6. **Vendor dependencies for offline builds**

---

## Signing & Verification Policy (v1)

| Layer | Requirement | Tools / Files |
|-------|-------------|---------------|
| Package authors | Подписване на релийз артефакт с **ed25519** | `zpm signing init`, `.zpm/vendor/signatures.sig` |
| Registry | Проверка на подписи + trust list | `registry/signing_keys.json`, `registry_server.py` |
| Clients (`zpm vendor`) | Валидация на hash + подпис преди cache | `VendorCache.verify_package`, `.zpm/vendor/hashes.sha256` |

- Нов ключ ⇒ bump MINOR версия + обновяване на trust store;
- Пакет без подпис е позволен само ако `zpm.toml` зададе `signatures_enabled=false` (отразява се в `zpm.lock` metadata);
- Trust store по подразбиране: `~/.zpm/keys/trust_store.json`, override чрез `ZPM_TRUST_STORE`.

## Lockfile & Vendor Cache Requirements

1. `zpm.lock` е source-of-truth; CI/Release използват единствено него при build.
2. `lockfile_version` + `generated_at` се обновяват при всяко `zpm lock`.
3. Vendor cache съдържа:
   - `metadata.json` (package → version/source/path/hash)
   - `hashes.sha256`, `signatures.sig`
   - `{name}-{version}/` директория с копие на пакета
4. Release pipeline изпълнява `zpm vendor --verify` или `VendorCache.verify_all_packages()`.

## Registry Compatibility & Mirrors

- Официален registry: `https://registry.zhar.bg`; mirror: `https://mirror.vi-lab.eu/zpm`; локален fallback: `file://./registry`.
- Клиентите могат да дефинират mirrors:
  ```toml
  [zpm.mirrors]
  primary = "https://registry.zhar.bg"
  mirror1 = "https://mirror.vi-lab.eu/zpm"
  fallback = "file://./registry"
  ```
- Registry API връща `X-ZPM-Protocol-Version: 1` и публикува `compatibility.json`, описващ минимална версия на клиента.
- Пакетите трябва да спазват SemVer и да публикуват SHA256 + подпис; нарушението води до оттегляне от registry.

## CI Smoke Tests & Examples

- `pytest tests/zpm/test_smoke.py` – гарантира, че `zpm.lock` и vendor cache работят (hash + подпис stub).
- (Планирано) GitHub Actions `zpm-smoke.yml`: `zpm init`/`zpm add`/`zpm lock`/`zpm vendor` срещу локален registry от `registry/`.
- Интеграционни примери живеят в `examples/mvp_0.1_basic.zhar` и бъдещ `examples/zpm/` (todo: миграция).

