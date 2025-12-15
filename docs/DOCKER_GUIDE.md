# 🐳 Docker Guide за ЖАР

Пълно ръководство за използване на Docker с ЖАР проектите.

## 📋 Съдържание

1. [Playground](#playground)
2. [Web Calculator](#web-calculator)
3. [Docker Compose](#docker-compose)
4. [Production Deployment](#production-deployment)

## 🌐 Playground

### Бърз старт

```bash
cd playground_v3
docker build -t zhar-playground -f Dockerfile ..
docker run -p 1001:8080 zhar-playground
```

Отворете: **http://localhost:1001**

### С Docker Compose

```bash
cd playground_v3
docker-compose up -d
```

### Build опции

```bash
# Build с кеш
docker build -t zhar-playground -f Dockerfile ..

# Build без кеш
docker build --no-cache -t zhar-playground -f Dockerfile ..

# Build с тег
docker build -t zhar-playground:latest -f Dockerfile ..
```

## 🧮 Web Calculator

### Бърз старт

```bash
cd hero_projects/web_calculator
docker build -t zhar-calculator -f Dockerfile ../..
docker run -p 1002:5000 zhar-calculator
```

Отворете: **http://localhost:1002**

### С Docker Compose

```bash
cd hero_projects/web_calculator
docker-compose up -d
```

## 🚀 Docker Compose (Всички услуги)

### Стартиране

```bash
# От корена на проекта
docker-compose up -d
```

Това стартира всички услуги:
- 📚 **Documentation** на порт 1000: http://localhost:1000
- 🎮 **Playground** на порт 1001: http://localhost:1001
- 🧮 **Web Calculator** на порт 1002: http://localhost:1002
- 🌐 **Web Interpreter** на порт 1003: http://localhost:1003
- 🖥️ **Dashboard** на порт 1004: http://localhost:1004

### Команди

```bash
# Стартиране
docker-compose up -d

# Спиране
docker-compose down

# Преглед на логове
docker-compose logs -f

# Рестартиране
docker-compose restart

# Статус
docker-compose ps
```

## 🏭 Production Deployment

### Оптимизация

```bash
# Multi-stage build за по-малък image
docker build --target production -t zhar-playground:prod -f Dockerfile ..
```

### Environment variables

```bash
docker run -p 1001:8080 \
  -e FLASK_ENV=production \
  -e PYTHONPATH=/app/.. \
  zhar-playground
```

### Health checks

Всички контейнери имат health checks:

```bash
# Проверка на health
docker ps
# Вижте колоната STATUS за health status
```

### Volumes

```bash
# Mount на ЖАР core за development
docker run -p 1001:8080 \
  -v $(pwd)/core:/app/../core:ro \
  zhar-playground
```

## 🔒 Security

### Non-root user

Всички контейнери използват non-root user (`zhar`):

```dockerfile
RUN useradd -m -u 1000 zhar && chown -R zhar:zhar /app
USER zhar
```

### Best practices

- ✅ Non-root user
- ✅ Minimal base image (python:3.10-slim)
- ✅ Health checks
- ✅ Read-only volumes
- ✅ .dockerignore за по-малък build context

## 📊 Мониторинг

### Логове

```bash
# Playground
docker logs zhar-playground -f

# Web Calculator
docker logs zhar-web-calculator -f

# Всички
docker-compose logs -f
```

### Статус

```bash
# Health status
docker ps --format "table {{.Names}}\t{{.Status}}"

# Resource usage
docker stats
```

## 🔧 Troubleshooting

### Проблем: Контейнерът не стартира

```bash
# Проверка на логове
docker logs <container-name>

# Проверка на конфигурация
docker-compose config
```

### Проблем: Port вече е зает

```bash
# Промяна на порт в docker-compose.yml
ports:
  - "8081:8080"  # Вместо 8080:8080
```

### Проблем: ЖАР core не се намира

```bash
# Проверка на PYTHONPATH
docker exec <container-name> env | grep PYTHONPATH

# Mount на core директория
docker run -v $(pwd)/core:/app/../core:ro ...
```

## 📚 Примери

### Development

```bash
# Build и run с hot reload (ако се използва volume mount)
docker-compose up --build
```

### Production

```bash
# Build production image
docker build -t zhar-playground:prod --target production -f Dockerfile ..

# Run с production настройки
docker run -d \
  --name zhar-playground \
  -p 1001:8080 \
  -e FLASK_ENV=production \
  --restart unless-stopped \
  zhar-playground:prod
```

## 🔗 Линкове

- **Docker Documentation**: https://docs.docker.com
- **Docker Compose**: https://docs.docker.com/compose
- **ЖАР Documentation**: https://docs.zhar-lang.org

