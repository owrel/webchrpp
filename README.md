# webchrpp

A small web IDE for CHR(PP) programs: a FastAPI backend parses, compiles and
runs constraints through `chrpypy` over a websocket, and a Vue 3 + Vite
frontend provides the editor and store view. Logical variables are not
handled yet, so avoid programs that rely on them.

## Installation & running

Everything runs in Docker — no local Python or Node setup is needed. You only
need Docker with the Compose plugin.

```sh
# Development (hot reload), frontend on :5173 and backend on :8000
docker compose -f docker-compose.dev.yml up

# Production build, served by FastAPI on :8000
docker compose -f docker-compose.prod.yml up -d --build
```

Development binds to `127.0.0.1` by default; set `BIND_ADDR=0.0.0.0` to
publish on all interfaces. Production binds to `0.0.0.0` by default; set
`BIND_ADDR=127.0.0.1` to restrict it to the host loopback. Stop either stack
with `docker compose -f <file> down`.
