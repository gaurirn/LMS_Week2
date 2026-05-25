import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Dev server on :5173 with /api proxied to FastAPI on :8000.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    open: true,
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
});
