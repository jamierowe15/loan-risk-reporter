// SPDX-License-Identifier: MIT
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Served from GitHub Pages at /<repo>/ ; BASE is set by the pipeline.
export default defineConfig({
  base: process.env.BASE ?? "./",
  plugins: [react()],
  build: { outDir: "dist", sourcemap: false, chunkSizeWarningLimit: 900 },
});
