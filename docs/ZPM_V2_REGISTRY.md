# ZPM v2: Central Registry with Signing and Policies

## Overview

ZPM v2 provides a central registry system with:
- Package signing (ed25519)
- Signature verification
- Trust store management
- zpm.lock file generation
- Vendor cache with verification
- Semver versioning with ranges
- Dependency resolution

## Features

### 1. Semver Versioning

Full Semver 2.0.0 support:
- Version parsing: `1.2.3`, `1.2.3-alpha`, `1.2.3+build.1`
- Version comparison
- Version ranges: `^1.0.0`, `~1.0.0`, `>=1.0.0`, `<=2.0.0`, `*`
- Pre-release versions: `alpha`, `beta`, `rc`
- Build metadata: `+build.1`

### 2. Package Signing

Ed25519 signature system:
- Key generation (ed25519)
- Signature generation
- Signature verification
- Trust store management
- Automatic signing on publish
- Automatic verification on install

### 3. Dependency Resolution

SAT solver-based dependency resolution:
- Version range resolution
- Conflict detection
- Dependency graph construction
- Recursive dependency resolution

### 4. Lock File (zpm.lock)

Deterministic dependency locking:
- Lock file generation
- Lock file validation
- Package version locking
- Hash and signature locking

### 5. Vendor Cache

Offline-friendly vendor cache:
- Package caching
- Hash verification (SHA256)
- Signature verification
- Metadata management
- Cache validation

### 6. Central Registry

HTTP API registry server:
- Package publishing
- Package download
- Package search
- Package metadata
- Signature verification
- Trust store management

## Usage

### Initialize Package

```bash
zpm init my-package --version 1.0.0 --description "My package"
```

### Add Dependency

```bash
# Add dependency with version range
zpm add math --version "^1.0.0"

# Add dependency from std
zpm add io --source std

# Add dependency from zharlibs
zpm add my-lib --source zharlibs
```

### Generate Lock File

```bash
zpm lock
```

### Vendor Dependencies

```bash
zpm vendor
```

### Verify Packages

```bash
zpm verify
```

### Publish Package

```bash
zpm publish
```

## Registry Server

### Start Server

```bash
python -m zpm.registry_server
```

### API Endpoints

- `GET /api/health` - Health check
- `GET /api/packages` - List all packages
- `GET /api/packages/<name>` - Get package metadata
- `GET /api/packages/<name>/versions` - List package versions
- `GET /api/packages/<name>/<version>` - Get specific version
- `GET /api/packages/<name>/<version>/download` - Download package
- `POST /api/publish` - Publish package
- `GET /api/search?q=<query>` - Search packages
- `GET /api/trust/keys` - List trusted keys
- `POST /api/trust/keys` - Add trusted key
- `DELETE /api/trust/keys/<key_id>` - Remove trusted key

## Security

### Signing

Packages are signed with ed25519:
- Private key stored in `~/.zpm/keys/private_key.pem`
- Public key stored in `~/.zpm/keys/public_key.pem`
- Signatures stored in `.zpm/vendor/signatures.sig`

### Trust Store

Trusted keys stored in `~/.zpm/trust/trusted_keys.json`:
- Manual key addition
- Automatic verification
- Key revocation support

### Verification

Packages are verified on:
- Install (hash + signature)
- Vendor (hash + signature)
- Download (hash + signature)

## File Structure

```
.zpm/
├── vendor/
│   ├── {name}-{version}/
│   ├── metadata.json
│   ├── hashes.sha256
│   └── signatures.sig
├── keys/
│   ├── private_key.pem
│   └── public_key.pem
└── trust/
    └── trusted_keys.json

registry/
├── index.json
└── packages/
    └── {name}/
        └── {version}/
            └── {name}-{version}.zhar

zpm.toml
zpm.lock
```

## Examples

### Example zpm.toml

```toml
[package]
name = "my-package"
version = "1.0.0"
description = "My package"
authors = ["Author <author@example.com>"]
license = "MIT"
repository = "https://github.com/example/my-package"

[dependencies]
math = "^1.0.0"
io = { version = "^1.0.0", source = "std" }
my-lib = { version = "^1.0.0", source = "zharlibs" }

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

### Example zpm.lock

```json
{
  "version": "1",
  "packages": {
    "math": {
      "name": "math",
      "version": "1.0.0",
      "source": "registry",
      "hash": "sha256:...",
      "signature": "...",
      "dependencies": {}
    },
    "io": {
      "name": "io",
      "version": "1.0.0",
      "source": "std",
      "path": "std/io",
      "dependencies": {}
    }
  },
  "metadata": {
    "generated_at": "2024-11-12T00:00:00Z",
    "lockfile_version": "1"
  }
}
```

## Best Practices

1. **Always use lock files** - For reproducible builds
2. **Verify packages** - Before installing or using
3. **Use version ranges** - For flexibility (`^1.0.0` instead of `1.0.0`)
4. **Vendor dependencies** - For offline builds
5. **Sign packages** - Before publishing
6. **Trust store management** - Only trust known publishers
7. **Regular updates** - Keep dependencies up to date

## References

- **ZPM Spec**: `docs/ZPM_SPEC.md`
- **Semver**: https://semver.org/
- **ed25519**: https://ed25519.cr.yp.to/

