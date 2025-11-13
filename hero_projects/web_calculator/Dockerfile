FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Add parent directories to path for ЖАР core imports
ENV PYTHONPATH=/app/../../..:${PYTHONPATH}

# Copy application files
COPY server.py .
COPY static/ ./static/
COPY templates/ ./templates/

# Create non-root user for security
RUN useradd -m -u 1000 zhar && chown -R zhar:zhar /app
USER zhar

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/api/status')" || exit 1

# Run server
CMD ["python", "server.py"]

