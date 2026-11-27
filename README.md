# webchrpp

A little web IDE for CHR(PP). You write rules in the browser, a FastAPI
backend compiles them with `chrpypy` and runs them over a websocket, and the
Vue 3 + Vite frontend shows the editor and the constraint store.
logical variables aren't implemented yet, so programs that depend on them
won't work.

## Running it

You don't need Python or Node installed. Everything happens in Docker, so
Docker with Compose is all you need.

```sh
# dev, with hot reload. frontend on :5173, backend on :8000
docker compose -f docker-compose.dev.yml up

# closer to prod: build it, then run in the background
docker compose -f docker-compose.prod.yml up -d --build
```

The prod image builds the frontend and FastAPI serves it on :8000.

In dev the ports are bound to `127.0.0.1`, so it's only reachable from your
own machine. Set `BIND_ADDR=0.0.0.0` if you want to open it up. Prod does the
opposite — it listens on `0.0.0.0` out of the box, and `BIND_ADDR=127.0.0.1`
keeps it local. Stop either one with `docker compose -f <file> down`.
