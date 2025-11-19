FROM mcr.microsoft.com/devcontainers/python:3.11

RUN apt-get update && \
    apt-get install -y --no-install-recommends git curl build-essential graphviz && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /workspace

