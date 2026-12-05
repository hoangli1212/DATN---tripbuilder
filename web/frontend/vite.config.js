import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Khi chay "npm run dev": moi yeu cau /api chuyen sang backend FastAPI (cong 8000)
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
});
