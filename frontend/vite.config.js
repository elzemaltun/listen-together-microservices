import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// During development the page is served by Vite (port 5173) and the API by
// the room service (port 8000) and catalogue-service (port 8001). Vite forwards these paths, so the browser
// only ever talks to one address. Later, nginx does the same job.
const rooms = "http://localhost:8000";
const catalogue = "http://localhost:8001";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/rooms": { target: rooms, ws: true },
      "/catalogue": catalogue,
      "/audio": catalogue,
    },
  },
});
