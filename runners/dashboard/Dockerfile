# ═══════════════════════════════════════════════════════════════════════════════
# ЖАР Runner Dashboard - Docker Container
# ═══════════════════════════════════════════════════════════════════════════════
# Build: 01.12.2025 (Декември 2025)
# ═══════════════════════════════════════════════════════════════════════════════
FROM python:3.11-slim

LABEL maintainer="ЖАР Team"
LABEL description="ЖАР Runner Dashboard"
LABEL build.date="01.12.2025"
LABEL build.year="2025"
LABEL build.month="12"
LABEL build.day="01"
LABEL version="3.1.0"

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Docker CLI for container management
RUN curl -fsSL https://get.docker.com | sh

# Install Python dependencies
RUN pip install --no-cache-dir \
    flask \
    flask-cors \
    gunicorn \
    psutil

# Copy dashboard files
COPY runners/dashboard/server.py /app/server.py

# Set environment
ENV PYTHONPATH=/app:${PYTHONPATH}
ENV FLASK_ENV=production

# Expose port
EXPOSE 9000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD curl -f http://localhost:9000/api/status || exit 1

# Run with gunicorn for production
CMD ["gunicorn", "--bind", "0.0.0.0:9000", "--workers", "2", "--threads", "4", "server:app"]

