# 🐳 Docker Services - ЖАР

Пълна списък на всички Docker услуги и техните портове.

## 📋 Услуги

| Услуга | Порт | URL | Описание |
|--------|------|-----|----------|
| **zhar-docs** | 1000 | http://localhost:1000 | Documentation Site (MkDocs) |
| **zhar-playground** | 1001 | http://localhost:1001 | Interactive Playground |
| **zhar-calculator** | 1002 | http://localhost:1002 | Web Calculator Demo |
| **zhar-web** | 1003 | http://localhost:1003 | Web Interpreter |
| **zhar-dashboard** | 1004 | http://localhost:1004 | Runner Dashboard |

## 🚀 Бърз старт

### Стартиране на всички услуги

```bash
# От корена на проекта
docker compose up -d --build

# Или използвай скрипта
./scripts/docker_start_all.sh
```

### Проверка на статус

```bash
# Статус на всички контейнери
docker compose ps

# Health checks
docker compose ps --format "table {{.Service}}\t{{.Status}}\t{{.Ports}}"
```

### Логове

```bash
# Всички услуги
docker compose logs -f

# Конкретна услуга
docker compose logs -f zhar-playground
```

### Спиране

```bash
# Спиране на всички услуги
docker compose down

# Или използвай скрипта
./scripts/docker_stop_all.sh
```

## 🔧 Индивидуални услуги

### Documentation (zhar-docs)

```bash
# Стартиране
docker compose up -d zhar-docs

# Проверка
curl http://localhost:1000

# Логове
docker compose logs -f zhar-docs
```

### Playground (zhar-playground)

```bash
# Стартиране
docker compose up -d zhar-playground

# Проверка
curl http://localhost:1001/api/status

# Логове
docker compose logs -f zhar-playground
```

### Calculator (zhar-calculator)

```bash
# Стартиране
docker compose up -d zhar-calculator

# Проверка
curl http://localhost:1002/api/status

# Логове
docker compose logs -f zhar-calculator
```

### Web Interpreter (zhar-web)

```bash
# Стартиране
docker compose up -d zhar-web

# Проверка
curl http://localhost:1003/api/status

# Логове
docker compose logs -f zhar-web
```

### Dashboard (zhar-dashboard)

```bash
# Стартиране
docker compose up -d zhar-dashboard

# Проверка
curl http://localhost:1004/api/status

# Логове
docker compose logs -f zhar-dashboard
```

## 🔍 Health Checks

Всички услуги имат health checks:

```bash
# Проверка на health status
docker compose ps

# Очакван статус: (healthy)
```

## 📊 Мониторинг

### Resource Usage

```bash
# Resource usage на всички контейнери
docker stats

# Конкретен контейнер
docker stats zhar-playground
```

### Network

```bash
# Network информация
docker network inspect zhar-network
```

## 🔧 Troubleshooting

### Проблем: Порт вече е зает

```bash
# Проверка на заети портове
sudo lsof -i :1000
sudo lsof -i :1001
sudo lsof -i :1002
sudo lsof -i :1003
sudo lsof -i :1004

# Промяна на порт в docker-compose.yml
ports:
  - "1005:80"  # Вместо 1000:80
```

### Проблем: Контейнер не стартира

```bash
# Проверка на логове
docker compose logs <service-name>

# Проверка на конфигурация
docker compose config

# Рестартиране
docker compose restart <service-name>
```

### Проблем: Health check fail-ва

```bash
# Проверка на health check
docker inspect <container-name> | grep -A 10 Health

# Ръчна проверка
docker exec <container-name> curl http://localhost:<internal-port>/api/status
```

## 📚 Допълнителна информация

- [Docker Guide](DOCKER_GUIDE.md) - Пълно ръководство
- [docker-compose.yml](../../docker-compose.yml) - Главна конфигурация
- [scripts/docker_start_all.sh](../../scripts/docker_start_all.sh) - Стартиране на всички услуги

---

**ЖАР** – Българският програмен език 🇧🇬🔥

