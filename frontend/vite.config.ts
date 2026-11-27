import { fileURLToPath, URL } from "node:url";

import vue from "@vitejs/plugin-vue";
import { defineConfig } from "vite";

const backendUrl = process.env.VITE_BACKEND_URL ?? "http://localhost:8000";
const backendWsUrl = backendUrl.replace(/^http/, "ws");

export default defineConfig({
    plugins: [vue()],
    resolve: {
        alias: {
            "@": fileURLToPath(new URL("./src", import.meta.url)),
        },
    },
    server: {
        host: true,
        port: 5173,
        proxy: {
            // Dev server proxies API calls to the FastAPI backend.
            //
            // Keep the browser's Host header (changeOrigin: false) so the
            // backend can compare it against the Origin header. The websocket
            // endpoint rejects cross-origin connections, so rewriting Host to
            // the backend's internal name would make every dev connection look
            // cross-origin and get a 403.
            "/api": {
                target: backendUrl,
                changeOrigin: false,
            },
            "/ws": {
                target: backendWsUrl,
                ws: true,
                changeOrigin: false,
            },
        },
    },
    build: {
        outDir: "dist",
        sourcemap: false,
    },
});
