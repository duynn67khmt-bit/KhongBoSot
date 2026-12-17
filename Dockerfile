# syntax=docker/dockerfile:1
# KhongBoSot v1.1.0 — Multi-stage Dockerfile (Offline, Non-root, Tkinter + SQLite)
# Uses Debian Bookworm slim for exact ABI match between Python 3.11 and python3-tk.

FROM debian:bookworm-slim AS base

LABEL org.opencontainers.image.title="KhongBoSot" \
      org.opencontainers.image.description="Offline flood watch & door-to-door rescue triage software for commune/ward command desks" \
      org.opencontainers.image.version="1.1.0" \
      org.opencontainers.image.authors="Nguyen Ngoc Duy" \
      org.opencontainers.image.licenses="PolyForm-Noncommercial-1.0.0"

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PYTHONIOENCODING=utf-8 \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TZ=Asia/Ho_Chi_Minh

# Zero third-party pip packages (requirements.txt is intentionally empty).
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3 \
        python3-tk \
        fonts-dejavu-core \
        tzdata \
        ca-certificates \
    && ln -snf /usr/share/zoneinfo/${TZ} /etc/localtime \
    && echo "${TZ}" > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

# Unprivileged runtime user (UID/GID 1000)
RUN groupadd --gid 1000 appuser \
    && useradd --uid 1000 --gid 1000 --create-home --home-dir /home/appuser --shell /bin/sh appuser

WORKDIR /app

# Copy source code strictly filtered by .dockerignore (excludes du_lieu/, *.db, .git/, etc.)
COPY --chown=appuser:appuser . /app

# Ensure local SQLite data directory exists and belongs to non-root user
RUN mkdir -p /app/du_lieu && chown -R appuser:appuser /app/du_lieu


# -----------------------------------------------------------------------------
# Stage 2: Headless CI / Automated Test Runner (uses Xvfb for real tkinter GUI)
# -----------------------------------------------------------------------------
FROM base AS test

RUN apt-get update && apt-get install -y --no-install-recommends \
        xvfb \
        xauth \
    && rm -rf /var/lib/apt/lists/*

USER appuser

CMD ["xvfb-run", "-a", "-s", "-screen 0 1366x768x24", "python3", "kiem_tra.py"]


# -----------------------------------------------------------------------------
# Stage 3: Default Runtime Stage (minimal, non-root, offline-capable)
# -----------------------------------------------------------------------------
FROM base AS runtime

USER appuser

VOLUME ["/app/du_lieu"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD ["python3", "-c", "import sqlite3, tkinter, pathlib, sys; sys.exit(0 if pathlib.Path('/app/chay.py').is_file() else 1)"]

CMD ["python3", "chay.py"]