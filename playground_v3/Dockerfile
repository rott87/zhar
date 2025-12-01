# ═══════════════════════════════════════════════════════════════════════════════
# ЖАР Playground v3 - Docker Container
# ═══════════════════════════════════════════════════════════════════════════════
# Build: 01.12.2025 (Декември 2025)
# ═══════════════════════════════════════════════════════════════════════════════
FROM python:3.11-slim

LABEL maintainer="ЖАР Team"
LABEL description="ЖАР Interactive Playground"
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
COPY playground_v3/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Add parent directory to path for ЖАР core imports
ENV PYTHONPATH=/app:${PYTHONPATH}

# Copy ЖАР core (needed for imports)
COPY core/ ./core/

# Copy working examples for testing
COPY examples/working/ ./examples/working/

# Copy application files
COPY playground_v3/server.py ./server.py
COPY playground_v3/formatter.py ./formatter.py
COPY playground_v3/test_examples.py ./playground_v3/test_examples.py
COPY playground_v3/static/ ./static/

# Create templates directory (may not exist)
RUN mkdir -p ./templates

# Create non-root user for security
RUN useradd -m -u 1000 zhar && chown -R zhar:zhar /app
USER zhar

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/api/status')" || exit 1

# Run server
CMD ["python", "server.py"]
