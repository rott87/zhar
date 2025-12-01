# ═══════════════════════════════════════════════════════════════════════════════
# ЖАР Web Calculator - Docker Container
# ═══════════════════════════════════════════════════════════════════════════════
# Build: 01.12.2025 (Декември 2025)
# ═══════════════════════════════════════════════════════════════════════════════
FROM python:3.11-slim

LABEL maintainer="ЖАР Team"
LABEL description="ЖАР Web Calculator Demo"
LABEL build.date="01.12.2025"
LABEL build.year="2025"
LABEL build.month="12"
LABEL build.day="01"
LABEL version="3.1.0"

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY hero_projects/web_calculator/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Add parent directories to path for ЖАР core imports
ENV PYTHONPATH=/app:${PYTHONPATH}

# Copy ЖАР core (needed for imports)
COPY core/ ./core/

# Copy working examples for testing
COPY examples/working/ ./examples/working/

# Copy application files
COPY hero_projects/web_calculator/server.py ./server.py
COPY hero_projects/web_calculator/static/ ./static/

# Templates directory may not exist, create it if needed
RUN mkdir -p ./templates

# Create non-root user for security
RUN useradd -m -u 1000 zhar && chown -R zhar:zhar /app
USER zhar

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/api/status')" || exit 1

# Run server
CMD ["python", "server.py"]

