FROM cgr.dev/chainguard/node:latest
LABEL org.opencontainers.image.title="Insurance FSI hardened Node base" \
      org.opencontainers.image.description="Non-root Chainguard Node base for Insurance Domain FSI frontend" \
      org.opencontainers.image.vendor="Insurance Domain FSI" \
      org.opencontainers.image.source="https://github.com/zahiljohn-ms/INSURANCE-DOMAIN-FSI"
USER 10001
WORKDIR /app
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1
