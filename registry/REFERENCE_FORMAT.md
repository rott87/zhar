# Registry Reference Format

**Статус:** ✅ Reference Format (запазен)  
**Дата:** 2025-12-15  
**Версия:** 1.0.0

---

## 🎯 Цел

Този директорий (`registry/`) служи като **reference format** за ZPM registry структурата. Той дефинира:

- Структура на `index.json`
- Формат на package metadata
- Организация на packages/
- Версионна схема

---

## 📁 Структура

```
registry/
├── index.json          # Registry index с всички пакети
├── git.v               # Git version информация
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
├── README.md           # Официални пакети
└── REFERENCE_FORMAT.md # Този документ
```

---

## 📋 index.json Format

### Структура

```json
{
  "registry_version": "1.0.0",
  "registry_name": "zpm-registry",
  "description": "Official ZPM Registry for ЖАР packages",
  "last_updated": "2024-11-12T00:00:00Z",
  "packages": {
    "package-name": {
      "name": "package-name",
      "official": true,
      "latest_version": "1.0.0",
      "versions": {
        "1.0.0": {
          "version": "1.0.0",
          "description": "Package description",
          "authors": ["Author Name <email@example.com>"],
          "license": "MIT",
          "repository": "https://git.vi-lab.eu/orion/zhar",
          "source": "std|registry",
          "path": "std/math",
          "dependencies": {},
          "published": "2024-11-12T00:00:00Z",
          "hash": "sha256:...",
          "size": 0
        }
      }
    }
  },
  "statistics": {
    "total_packages": 3,
    "total_downloads": 0
  }
}
```

### Поля

| Поле | Тип | Описание |
|------|-----|----------|
| `registry_version` | string | Версия на registry формата |
| `registry_name` | string | Име на registry |
| `description` | string | Описание |
| `last_updated` | string (ISO 8601) | Последна актуализация |
| `packages` | object | Речник от пакети |
| `statistics` | object | Статистики |

### Package Metadata

| Поле | Тип | Описание |
|------|-----|----------|
| `name` | string | Име на пакета |
| `official` | boolean | Дали е официален пакет |
| `latest_version` | string | Последна версия |
| `versions` | object | Речник от версии |
| `downloads` | number | Брой изтегляния |
| `created_at` | string (ISO 8601) | Дата на създаване |

### Version Metadata

| Поле | Тип | Описание |
|------|-----|----------|
| `version` | string | Semver версия |
| `description` | string | Описание |
| `authors` | array | Автори |
| `license` | string | Лиценз |
| `repository` | string | Git repository URL |
| `homepage` | string | Homepage URL |
| `keywords` | array | Ключови думи |
| `source` | string | Източник (std/registry) |
| `path` | string | Път към пакета |
| `dependencies` | object | Зависимости |
| `dev_dependencies` | object | Dev зависимости |
| `published` | string (ISO 8601) | Дата на публикуване |
| `hash` | string | SHA-256 hash |
| `signature` | object | Ed25519 подпис (опционално) |
| `signature_verified` | boolean | Дали подписът е верифициран |
| `size` | number | Размер в bytes |

---

## 🔐 Security Fields

### Signature Format

```json
{
  "signature": {
    "signature": "base64-encoded-signature",
    "public_key": "base64-encoded-public-key",
    "algorithm": "ed25519",
    "timestamp": "2025-12-15T10:00:00Z"
  },
  "signature_verified": true
}
```

### Hash Format

```
sha256:<hex-encoded-hash>
```

---

## 📦 Package Structure

### packages/ Directory

```
packages/
└── <package-name>/
    └── <version>/
        ├── zpm.toml          # Package manifest
        ├── *.zhar            # Source files
        └── ...               # Other files
```

### zpm.toml Format

```toml
[package]
name = "package-name"
version = "1.0.0"
description = "Package description"
authors = ["Author Name <email@example.com>"]
license = "MIT"
repository = "https://git.vi-lab.eu/orion/zhar"

[dependencies]
other-package = "1.0.0"

[dev-dependencies]
test-lib = "1.0.0"
```

---

## 🔄 Версиониране

### Registry Format Version

- **1.0.0** - Първоначален формат
- **1.1.0** - Добавени security полета (signature, hash)
- **2.0.0** - Breaking changes (ако има)

### Package Version

Следва [Semantic Versioning 2.0.0](https://semver.org/):

- `MAJOR.MINOR.PATCH`
- `MAJOR.MINOR.PATCH-prerelease`
- `MAJOR.MINOR.PATCH+build`

---

## 📚 Референси

- [ZPM Security Model](../docs/ZPM_SECURITY_MODEL.md)
- [ZPM Spec](../docs/ZPM_SPEC.md)
- [Semantic Versioning](https://semver.org/)

---

**ЖАР** – Българският програмен език 🇧🇬🔥

