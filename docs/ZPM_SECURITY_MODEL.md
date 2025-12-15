# ZPM Security Model

**Версия:** 3.1.0  
**Дата:** 2025-12-15  
**Статус:** Нормативен документ

---

## Преглед

ZPM (Zhar Package Manager) използва криптографски подписи, trust store и reproducible installs за гарантиране на сигурността на пакетите.

## Security Features

| Feature | Статус | Описание |
|---------|--------|----------|
| Package Signing | ✅ Ready | ed25519 подписи за пакети |
| Trust Store | ✅ Ready | Управление на доверени ключове |
| Lock Files | ✅ Ready | Reproducible installs |
| Security Policies | ✅ Ready | Политики за подписи и валидация |
| Reproducible Builds | ✅ Ready | Детерминирани build артефакти |

---

## 1. Package Signing

### Алгоритъм

**ed25519** (Edwards-curve Digital Signature Algorithm)

- **Почему ed25519?**
  - Бърз (по-бърз от RSA/ECDSA)
  - Малки подписи (64 bytes)
  - Криптографски сигурен
  - Стандартизиран (RFC 8032)

### Какво се подписва?

1. **Package Tarball**
   - SHA-256 hash на package директорията
   - Подписът се съхранява в `signatures.sig`

2. **Package Metadata**
   - `name`, `version`, `dependencies`
   - `author`, `description`
   - `source`, `hash`

3. **Lock File** (опционално)
   - `zpm.lock` може да се подпише за гарантиране на integrity

### Подписване на пакет

```python
from zpm.signing import SigningSystem

signing = SigningSystem()

# Генериране на ключова двойка
key_pair = signing.generate_key_pair()
signing.save_key_pair(key_pair)

# Подписване на пакет
signature = signing.sign_package(package_path)
# signature.signature - base64-encoded подпис
# signature.public_key - base64-encoded публичен ключ
```

### Верификация на подпис

```python
from zpm.signing import SigningSystem, Signature

signing = SigningSystem()
signature = Signature.from_dict(signature_data)

# Верификация
is_valid = signing.verify_package(package_path, signature)
```

---

## 2. Trust Store

### Локация

**По подразбиране:** `~/.zpm/trust/trusted_keys.json`

**Override:** `ZPM_TRUST_STORE` environment variable

### Структура

```json
{
  "keys": {
    "author-key-id": {
      "public_key": "base64-encoded-public-key",
      "source": "manual|registry|web-of-trust",
      "trusted": true,
      "added_at": "2025-12-15T10:00:00Z",
      "expires_at": "2026-12-15T10:00:00Z"
    }
  }
}
```

### Trust Levels

| Level | Описание | Използване |
|-------|----------|------------|
| `ULTIMATE` | Пълно доверие (официален registry) | Официални пакети |
| `FULL` | Пълно доверие от потребител | Потребителски пакети |
| `MARGINAL` | Частично доверие | Web of Trust |
| `NEVER` | Никога не доверявай | Blacklist |

### Управление на Trust Store

```python
from zpm.signing import TrustStore

trust_store = TrustStore()

# Добавяне на доверен ключ
trust_store.add_trusted_key(
    key_id="author-key",
    public_key="base64-encoded-key",
    source="manual"
)

# Проверка на доверие
is_trusted = trust_store.is_trusted(public_key)

# Премахване на ключ
trust_store.remove_trusted_key(key_id)
```

### CLI команди

```bash
# Добавяне на ключ
zpm trust add <key-id> <public-key>

# Преглед на доверени ключове
zpm trust list

# Премахване на ключ
zpm trust remove <key-id>
```

---

## 3. Security Policies

### Signature Policies

| Policy | Описание | Поведение |
|--------|----------|-----------|
| `ENFORCE` | Изисква валиден подпис | Fail ако няма/невалиден подпис |
| `WARN` | Предупреждава за липсващ подпис | Warning, но продължава |
| `NONE` | Не проверява подписи | Без проверка |

### Конфигурация

```toml
# zpm.toml
[security]
signature_policy = "enforce"  # enforce, warn, none
require_hash_verification = true
allow_untrusted_keys = false
quarantine_on_failure = true
audit_logging_enabled = true
```

### Security Manager

```python
from zpm.security_policies import (
    SecurityManager,
    SecurityPolicyConfig,
    SignaturePolicy
)

config = SecurityPolicyConfig(
    signature_policy=SignaturePolicy.ENFORCE,
    require_hash_verification=True,
    allow_untrusted_keys=False,
    quarantine_on_failure=True
)

manager = SecurityManager(config)

# Верификация на пакет
is_valid = manager.verify_package_signature(
    package_path,
    signature,
    package_name,
    package_version
)
```

---

## 4. Reproducible Installs

### Lock Files

**Файл:** `zpm.lock`

**Структура:**
```toml
[metadata]
lockfile_version = "1"
generated_at = "2025-12-15T10:00:00Z"
generator = "zpm 3.1.0"

[packages]
my-package = { version = "1.0.0", source = "registry", hash = "sha256:..." }
```

### Hash Verification

Всички пакети се хешират с **SHA-256**:

```python
import hashlib

def calculate_package_hash(package_path: Path) -> str:
    sha256 = hashlib.sha256()
    # Hash на всички файлове в пакета
    for file_path in package_path.rglob("*"):
        if file_path.is_file():
            sha256.update(file_path.read_bytes())
    return sha256.hexdigest()
```

### Reproducible Build

```bash
# Генериране на lock file
zpm lock

# Install от lock file (reproducible)
zpm install --locked

# Verify всички пакети
zpm vendor --verify
```

---

## 5. Key Management

### Генериране на ключове

```bash
# Генериране на нова ключова двойка
zpm signing init

# Публичен ключ се съхранява в:
# ~/.zpm/keys/public_key.pem

# Приватен ключ се съхранява в:
# ~/.zpm/keys/private_key.pem
```

### Backup на ключове

**ВАЖНО:** Приватен ключ трябва да се backup-ва на сигурно място!

```bash
# Export на публичен ключ (за споделяне)
zpm signing export-public > public_key.pem

# Backup на приватен ключ (запази на сигурно място!)
cp ~/.zpm/keys/private_key.pem ~/backup/private_key.pem
```

### Key Rotation

1. Генериране на нов ключ
2. Подписване на нови пакети с новия ключ
3. Добавяне на новия ключ в trust store
4. Старият ключ остава валиден за стари пакети

---

## 6. Валидация

### Package Verification Flow

```
1. Download package
   ↓
2. Check hash (SHA-256)
   ↓
3. Verify signature
   ↓
4. Check trust store (is key trusted?)
   ↓
5. Security policy check
   ↓
6. Install or quarantine
```

### Error Handling

| Грешка | Поведение |
|--------|-----------|
| Hash mismatch | ❌ Fail (package corrupted) |
| Invalid signature | ❌ Fail (package tampered) |
| Untrusted key | ⚠️ Warn/Fail (зависи от policy) |
| Missing signature | ⚠️ Warn/Fail (зависи от policy) |

---

## 7. Audit Logging

### Локация

**По подразбиране:** `~/.zpm/security/audit.log`

### Съдържание

```
2025-12-15T10:00:00Z INFO package-installed my-package 1.0.0 signature-valid
2025-12-15T10:01:00Z WARN package-install-failed suspicious-pkg 1.0.0 untrusted-key
2025-12-15T10:02:00Z INFO trust-key-added author-key manual
```

---

## 8. Best Practices

### За Package Authors

1. ✅ Винаги подписвайте пакетите си
2. ✅ Публикувайте публичния си ключ на сигурно място
3. ✅ Използвайте key rotation при компрометиране
4. ✅ Не споделяйте приватен ключ

### За Package Consumers

1. ✅ Използвайте `ENFORCE` policy в production
2. ✅ Регулярно обновявайте trust store
3. ✅ Проверявайте audit logs
4. ✅ Използвайте lock files за reproducible installs

### За Registry Operators

1. ✅ Валидирайте подписи при публикуване
2. ✅ Поддържайте trust list за официални ключове
3. ✅ Логвайте всички операции
4. ✅ Имплементирайте key rotation процедури

---

## 9. Security Considerations

### Threat Model

| Threat | Mitigation |
|--------|------------|
| Package tampering | Hash + Signature verification |
| Untrusted packages | Trust store + Security policies |
| Key compromise | Key rotation + Revocation |
| Supply chain attack | Reproducible builds + Lock files |

### Limitations

1. **Trust Store Security**
   - Trust store файлът не е подписан (може да се манипулира)
   - Решение: Използвай read-only permissions или подписан trust store

2. **Key Distribution**
   - Публичните ключове се разпространяват out-of-band
   - Решение: Web of Trust или Certificate Authority

3. **Reproducible Builds**
   - Зависи от build environment
   - Решение: Docker containers или Nix

---

## 10. Implementation Details

### Signing System

**Файл:** `zpm/signing.py`

**Класове:**
- `SigningSystem` - Подписване и верификация
- `TrustStore` - Управление на доверени ключове
- `KeyPair` - Ed25519 ключова двойка
- `Signature` - Package подпис

### Security Policies

**Файл:** `zpm/security_policies.py`

**Класове:**
- `SecurityManager` - Управление на security политики
- `SecurityPolicyConfig` - Конфигурация на политики
- `SignaturePolicy` - Политики за подписи
- `TrustLevel` - Нива на доверие

### Vendor Cache

**Файл:** `zpm/vendor.py`

**Функционалност:**
- Кеширане на пакети
- Hash verification
- Signature verification
- Trust store integration

---

## 11. References

- [RFC 8032 - Ed25519](https://tools.ietf.org/html/rfc8032)
- [The Update Framework (TUF)](https://theupdateframework.io/)
- [Reproducible Builds](https://reproducible-builds.org/)
- [Supply Chain Security](https://owasp.org/www-community/Supply_Chain_Attacks)

---

**ЖАР** – Българският програмен език 🇧🇬🔥

