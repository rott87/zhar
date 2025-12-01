# ═══════════════════════════════════════════════════════════════════════════════
# ЖАР Rust Test Runner
# ═══════════════════════════════════════════════════════════════════════════════
# Build: 01.12.2025 (Декември 2025)
# ═══════════════════════════════════════════════════════════════════════════════
FROM rust:1.75-slim

LABEL maintainer="ЖАР Team"
LABEL description="ЖАР Rust Test Runner"
LABEL build.date="01.12.2025"
LABEL build.year="2025"
LABEL build.month="12"
LABEL build.day="01"
LABEL version="3.1.0"
LABEL runner.type="rust-tests"

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    git \
    curl \
    pkg-config \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Rust tools
RUN rustup component add clippy rustfmt && \
    cargo install cargo-tarpaulin cargo-nextest cargo-audit || true

# Copy rust_core
COPY rust_core/ /app/rust_core/
COPY lsp/ /app/lsp/

WORKDIR /app/rust_core

# Build dependencies first (for caching)
RUN cargo fetch

# Create test results directory
RUN mkdir -p /app/test-results

# Set environment
ENV RUST_BACKTRACE=1
ENV CARGO_TERM_COLOR=always

# Health check
HEALTHCHECK --interval=60s --timeout=10s --retries=3 \
    CMD cargo --version || exit 1

# Default command - run all tests
CMD ["sh", "-c", "cargo test --all-features 2>&1 | tee /app/test-results/rust-tests.log && cargo clippy --all-targets -- -D warnings 2>&1 | tee /app/test-results/clippy.log"]

