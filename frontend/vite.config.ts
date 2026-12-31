import { createThemeBootstrapScript } from "@buenhyden/design-system/core/theme-bootstrap";
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
    {
      // Sets the color mode before the first paint. Tauri adds the hash of the script to the CSP.
      name: "design-system-bootstrap",
      transformIndexHtml: () => [
        {
          tag: "script",
          children: createThemeBootstrapScript({ defaultSkin: "console" }),
          injectTo: "head-prepend",
        },
      ],
    },
  ],
});
