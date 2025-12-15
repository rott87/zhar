# Registry Server - Production дисциплина

**Версия:** 1.0  
**Дата:** 2025-12-15  
**Статус:** Production Guide

---

## 🎯 Цел

Registry Server трябва да бъде **предвидима услуга** с production дисциплина, не просто "index.json в repo".

---

## ✅ Компоненти

### 1. Reference Format (Запазен)

**Локация:** `registry/`

**Статус:** ✅ Запазен като reference format

**Документация:** [REFERENCE_FORMAT.md](../registry/REFERENCE_FORMAT.md)

Този директорий дефинира:
- Структура на `index.json`
- Формат на package metadata
- Организация на packages/
- Версионна схема

---

## 🔐 Authentication (Auth)

### Система

**Файл:** `zpm/registry_auth.py`

**Компоненти:**
- JWT token authentication
- API key authentication
- User management
- Permission system

### Endpoints

#### Login

```bash
POST /api/auth/login
Content-Type: application/json

{
  "username": "user",
  "password": "password"
}
```

Response:
```json
{
  "success": true,
  "token": "jwt-token",
  "user": {
    "username": "user",
    "email": "user@example.com",
    "permissions": ["read", "publish"]
  }
}
```

#### Register

```bash
POST /api/auth/register
Content-Type: application/json

{
  "username": "user",
  "email": "user@example.com",
  "password": "password",
  "public_key": "base64-encoded-public-key"
}
```

Response:
```json
{
  "success": true,
  "message": "User created",
  "api_key": "api-key-token"
}
```

### Използване

#### JWT Token

```bash
# Login
curl -X POST http://localhost:8081/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "password"}'

# Use token
curl -X POST http://localhost:8081/api/publish \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{...}'
```

#### API Key

```bash
curl -X POST http://localhost:8081/api/publish \
  -H "Authorization: ApiKey <api-key>" \
  -H "Content-Type: application/json" \
  -d '{...}'
```

### Permissions

| Permission | Описание |
|------------|----------|
| `read` | Четене на пакети |
| `publish` | Публикуване на пакети |
| `admin` | Административни операции (trust keys, users) |

---

## 📝 Audit Logging

### Система

**Файл:** `zpm/registry_audit.py`

**Компоненти:**
- Audit logging за всички операции
- Security event tracking
- Compliance logging
- Интеграция със ZPM security model

### Логове

**Локация:** `registry/audit/`

**Файлове:**
- `audit.log` - Всички audit събития
- `security.log` - Security-related събития (WARN, ERROR, CRITICAL)

### Event Types

| Event Type | Описание |
|-------------|----------|
| `package-published` | Пакет публикуван |
| `package-downloaded` | Пакет изтеглен |
| `signature-verified` | Подпис верифициран |
| `signature-failed` | Подпис невалиден |
| `untrusted-key` | Непроверен ключ |
| `user-login` | Потребител влязъл |
| `permission-denied` | Отказан достъп |
| `unauthorized-access` | Неоторизиран достъп |

### Примерен Log Entry

```json
{
  "timestamp": "2025-12-15T10:00:00Z",
  "level": "INFO",
  "event_type": "package-published",
  "message": "Package my-package@1.0.0 published by user (signature verified)",
  "user": "user",
  "package_name": "my-package",
  "package_version": "1.0.0",
  "metadata": {
    "signature_verified": true,
    "hash": "sha256:..."
  }
}
```

### Query Logs

```python
from zpm.registry_audit import AuditLogger, AuditEventType, AuditLogLevel

audit_logger = AuditLogger()

# Query logs
logs = audit_logger.query_logs(
    event_type=AuditEventType.PACKAGE_PUBLISHED,
    user="user",
    limit=100,
)
```

---

## 🔒 Security Integration

### ZPM Security Model

Registry Server е интегриран със ZPM Security Model:

1. **Package Signing**
   - Ed25519 подписи
   - Верификация при публикуване
   - Trust store интеграция

2. **Trust Store**
   - Управление на доверени ключове
   - API endpoints за управление
   - Audit logging на промени

3. **Security Policies**
   - ENFORCE/WARN/NONE
   - Интеграция със ZPM security policies

### Flow

```
1. User публикува пакет с подпис
   ↓
2. Registry верифицира подпис
   ↓
3. Проверява trust store
   ↓
4. Логва в audit log
   ↓
5. Приема или отхвърля пакета
```

---

## 🚀 Production Deployment

### Environment Variables

```bash
# Auth
REGISTRY_SECRET_KEY=<secret-key>  # JWT secret
REGISTRY_AUTH_ENABLED=true

# Audit
REGISTRY_AUDIT_ENABLED=true
REGISTRY_AUDIT_DIR=/var/log/zpm-registry/audit

# Registry
REGISTRY_DIR=/var/lib/zpm-registry
REGISTRY_PORT=8081
```

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY zpm/ ./zpm/
COPY registry/ ./registry/

ENV REGISTRY_DIR=/data/registry
ENV REGISTRY_AUDIT_DIR=/data/audit

VOLUME ["/data"]

EXPOSE 8081

CMD ["python", "-m", "zpm.registry_server"]
```

### Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:8081 \
  --access-logfile - \
  --error-logfile - \
  zpm.registry_server:app
```

---

## 📊 Monitoring

### Health Check

```bash
GET /api/health
```

Response:
```json
{
  "status": "ok",
  "version": "2.1.0",
  "protocol_version": "1",
  "packages_count": 10,
  "auth_enabled": true,
  "audit_enabled": true
}
```

### Metrics

- Package count
- Download count
- User count
- Audit log size
- Signature verification rate

---

## 🔧 Configuration

### Registry Server Config

```python
# registry/config.json
{
  "auth": {
    "enabled": true,
    "secret_key": "env:REGISTRY_SECRET_KEY",
    "jwt_expires_in": 3600
  },
  "audit": {
    "enabled": true,
    "log_dir": "registry/audit",
    "retention_days": 90
  },
  "security": {
    "require_signature": false,  # ENFORCE/WARN/NONE
    "allow_untrusted_keys": true
  }
}
```

---

## 📚 Референси

- [ZPM Security Model](ZPM_SECURITY_MODEL.md)
- [Registry Reference Format](../registry/REFERENCE_FORMAT.md)
- [ZPM Spec](ZPM_SPEC.md)

---

**ЖАР** – Българският програмен език 🇧🇬🔥

