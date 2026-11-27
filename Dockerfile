FROM python:3.14-slim AS backend

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

RUN apt-get update \
    && apt-get install -y --no-install-recommends git cmake make g++ \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY backend/app ./app
RUN uv sync --frozen --no-dev

RUN mkdir -p pickles \
    && .venv/bin/seemlesspy . -o /seemless.ts

FROM node:20-alpine AS frontend-build
WORKDIR /build

COPY frontend/package.json frontend/package-lock.json* ./
COPY frontend/seemlessts ./seemlessts
COPY frontend/scripts ./scripts
RUN sh scripts/install.sh
COPY frontend/ ./
COPY --from=backend /seemless.ts ./src/api/seemless.ts
RUN sh scripts/build.sh

FROM backend

COPY . .

COPY --from=frontend-build /build/dist ./frontend/dist

EXPOSE 8000

CMD ["sh", "/app/backend/scripts/start.sh"]
