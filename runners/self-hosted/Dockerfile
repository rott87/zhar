# ═══════════════════════════════════════════════════════════════════════════════
# ЖАР Self-Hosted CI Runner
# ═══════════════════════════════════════════════════════════════════════════════
# Build: 01.12.2025 (Декември 2025)
# ═══════════════════════════════════════════════════════════════════════════════
FROM ubuntu:22.04

LABEL maintainer="ЖАР Team"
LABEL description="ЖАР Self-Hosted CI Runner"
LABEL build.date="01.12.2025"
LABEL build.year="2025"
LABEL build.month="12"
LABEL build.day="01"
LABEL version="3.1.0"
LABEL runner.type="self-hosted-ci"

# Prevent interactive prompts
ENV DEBIAN_FRONTEND=noninteractive

WORKDIR /runner

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    git \
    gcc \
    g++ \
    make \
    cmake \
    pkg-config \
    libssl-dev \
    ca-certificates \
    gnupg \
    lsb-release \
    jq \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Install Python 3.11
RUN apt-get update && apt-get install -y \
    python3.11 \
    python3.11-venv \
    python3.11-dev \
    python3-pip \
    && rm -rf /var/lib/apt/lists/* \
    && update-alternatives --install /usr/bin/python python /usr/bin/python3.11 1 \
    && update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1

# Install Rust
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
ENV PATH="/root/.cargo/bin:${PATH}"
RUN rustup component add clippy rustfmt

# Install Node.js (for LSP testing)
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
    apt-get install -y nodejs && \
    rm -rf /var/lib/apt/lists/*

# Install Docker CLI (for nested container builds)
RUN curl -fsSL https://get.docker.com | sh

# Install Python testing tools
RUN pip3 install --no-cache-dir \
    pytest \
    pytest-cov \
    pytest-xdist \
    pytest-timeout \
    ruff \
    black \
    mypy \
    mkdocs-material

# Create runner user
RUN useradd -m -u 1000 runner && \
    mkdir -p /runner/work && \
    chown -R runner:runner /runner

# Copy runner scripts
COPY runners/self-hosted/entrypoint.sh /runner/entrypoint.sh
RUN chmod +x /runner/entrypoint.sh

# Set environment
ENV RUNNER_WORK_DIR=/runner/work
ENV PYTHONPATH=/runner/work:${PYTHONPATH}

# Health check
HEALTHCHECK --interval=60s --timeout=10s --retries=3 \
    CMD python --version && cargo --version && node --version || exit 1

USER runner
WORKDIR /runner/work

ENTRYPOINT ["/runner/entrypoint.sh"]
CMD ["--help"]

