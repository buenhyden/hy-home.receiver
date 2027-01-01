import { createThemeBootstrapScript } from "@buenhyden/design-system/core/theme-bootstrap";
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defaultClientConditions } from "vite";
import { configDefaults, defineConfig } from "vitest/config";

export default defineConfig({
  // The parser of documents runs in a worker. Its version for a page asks `document` for help.
  // This holds for the whole app: a new package with a "worker" version gets it on the page too.
  resolve: { conditions: ["worker", ...defaultClientConditions] },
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
  test: {
    exclude: [...configDefaults.exclude, "tests/*.build.test.*"],
    coverage: {
      provider: "v8",
      reporter: ["text", "lcov"],
      include: ["src/**/*.{ts,tsx}"],
      exclude: ["src/main.tsx", "src/**/*.d.ts"],
    },
  },
});
