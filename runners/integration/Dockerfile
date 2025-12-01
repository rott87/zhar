# ═══════════════════════════════════════════════════════════════════════════════
# ЖАР Integration Test Runner
# ═══════════════════════════════════════════════════════════════════════════════
# Build: 01.12.2025 (Декември 2025)
# ═══════════════════════════════════════════════════════════════════════════════
FROM python:3.11-slim

LABEL maintainer="ЖАР Team"
LABEL description="ЖАР Integration Test Runner"
LABEL build.date="01.12.2025"
LABEL build.year="2025"
LABEL build.month="12"
LABEL build.day="01"
LABEL version="3.1.0"
LABEL runner.type="integration-tests"

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    git \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --no-cache-dir \
    pytest \
    pytest-cov \
    pytest-timeout \
    requests \
    httpx \
    aiohttp

# Copy project
COPY . /app/

# Install project
RUN pip install --no-cache-dir -e ".[dev]" || pip install --no-cache-dir -e .

# Set environment
ENV PYTHONPATH=/app:${PYTHONPATH}
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Create test results directory
RUN mkdir -p /app/test-results

# Copy integration test script
COPY runners/integration/run_tests.sh /app/run_tests.sh
RUN chmod +x /app/run_tests.sh

# Health check
HEALTHCHECK --interval=60s --timeout=10s --retries=3 \
    CMD python -c "import core; print('Integration Runner OK')" || exit 1

# Default command
CMD ["/app/run_tests.sh"]

