FROM cgr.dev/chainguard/python:latest-dev AS builder
WORKDIR /wheels

FROM cgr.dev/chainguard/python:latest
LABEL org.opencontainers.image.title="Insurance FSI hardened Python base" \
      org.opencontainers.image.description="Non-root Chainguard Python base for Insurance Domain FSI services" \
      org.opencontainers.image.vendor="Insurance Domain FSI" \
      org.opencontainers.image.source="https://github.com/zahiljohn-ms/INSURANCE-DOMAIN-FSI"
USER 10001
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1
