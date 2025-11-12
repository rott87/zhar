# ZPM Registry - Official Package Registry

Official package registry for the ЖАР programming language.

## Structure

```
registry/
├── index.json          # Registry index with all packages
├── git.v               # Git version information
├── packages/           # Package storage
│   ├── math/
│   │   └── 1.0.0/
│   │       └── zpm.toml
│   ├── json/
│   │   └── 1.0.0/
│   │       └── zpm.toml
│   └── io/
│       └── 1.0.0/
│           └── zpm.toml
└── README.md
```

## Official Packages

### math (1.0.0)
Official math package - arithmetic, algebra, geometry, trigonometry, statistics.

**Source:** `std/math`

### json (1.0.0)
Official JSON package - JSON parsing, serialization, and manipulation.

**Source:** `std/json`

### io (1.0.0)
Official I/O package - file operations, console I/O, streams.

**Source:** `std/io`

## Usage

### Install package

```bash
zpm add math
zpm add json
zpm add io
```

### Using packages

```zhar
импортирай math
импортирай json
импортирай io

// Use math functions
нека резултат = math.сбор(10, 20)

// Use JSON functions
нека данни = json.парс('{"x": 10}')

// Use I/O functions
io.печат("Здравей, свят!")
```

## Registry Index

The `index.json` file contains metadata for all packages in the registry:

```json
{
  "registry_version": "1.0.0",
  "packages": {
    "math": {
      "name": "math",
      "official": true,
      "latest_version": "1.0.0",
      "versions": {
        "1.0.0": {
          "version": "1.0.0",
          "description": "...",
          "source": "std",
          "path": "std/math"
        }
      }
    }
  }
}
```

## Version Information

Git version information is stored in `git.v`:

- `VERSION_TAG` - Git tag or version
- `GIT_COMMIT` - Short commit hash
- `GIT_COMMIT_FULL` - Full commit hash
- `GIT_BRANCH` - Branch name
- `BUILD_DATE` - Build timestamp
- `REGISTRY_VERSION` - Registry format version

## License

All official packages are licensed under MIT.

