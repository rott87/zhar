# ═══════════════════════════════════════════════════════════════════════════════
# ЖАР Python Test Runner
# ═══════════════════════════════════════════════════════════════════════════════
# Build: 01.12.2025 (Декември 2025)
# ═══════════════════════════════════════════════════════════════════════════════
FROM python:3.11-slim

LABEL maintainer="ЖАР Team"
LABEL description="ЖАР Python Test Runner"
LABEL build.date="01.12.2025"
LABEL build.year="2025"
LABEL build.month="12"
LABEL build.day="01"
LABEL version="3.1.0"
LABEL runner.type="python-tests"

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python testing tools
RUN pip install --no-cache-dir \
    pytest \
    pytest-cov \
    pytest-xdist \
    pytest-timeout \
    pytest-asyncio \
    ruff \
    black \
    mypy \
    coverage \
    hypothesis

# Copy project
COPY . /app/

# Install project dependencies
RUN pip install --no-cache-dir -e ".[dev]" || pip install --no-cache-dir -e .

# Set environment
ENV PYTHONPATH=/app:${PYTHONPATH}
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Create test results directory
RUN mkdir -p /app/test-results

# Health check
HEALTHCHECK --interval=60s --timeout=10s --retries=3 \
    CMD python -c "import pytest; print('Runner OK')" || exit 1

# Default command - run all tests
CMD ["pytest", "tests/", "-v", "--cov=core", "--cov-report=xml:/app/test-results/coverage.xml", "--junitxml=/app/test-results/junit.xml"]

