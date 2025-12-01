# ═══════════════════════════════════════════════════════════════════════════════
# ЖАР Documentation Site - Production Docker Image
# ═══════════════════════════════════════════════════════════════════════════════
# Build: 01.12.2025 (Декември 2025)
# ═══════════════════════════════════════════════════════════════════════════════
FROM python:3.11-slim AS builder

WORKDIR /build
COPY mkdocs.yml .
COPY docs/ ./docs/

RUN pip install --no-cache-dir mkdocs-material && \
    mkdocs build

# Production image with Nginx
FROM nginx:alpine

LABEL maintainer="ЖАР Team"
LABEL description="ЖАР Documentation Site"
LABEL build.date="01.12.2025"
LABEL build.year="2025"
LABEL build.month="12"
LABEL build.day="01"
LABEL version="3.1.0"

# Копирай build-натите файлове
COPY --from=builder /build/site /usr/share/nginx/html

# Nginx конфигурация
RUN echo 'server { \
    listen 80; \
    server_name _; \
    root /usr/share/nginx/html; \
    index index.html; \
    location / { \
        try_files $uri $uri/ /index.html; \
    } \
    gzip on; \
    gzip_types text/html text/css application/javascript application/json; \
}' > /etc/nginx/conf.d/default.conf

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=3s \
    CMD wget -q --spider http://localhost/ || exit 1
