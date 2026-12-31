import { DesktopThemeProvider } from "@buenhyden/design-system/adapters/desktop";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import "./styles.css";

const root = document.getElementById("root");
if (root) {
  createRoot(root).render(
    <DesktopThemeProvider defaultSkin="console">
      <App />
    </DesktopThemeProvider>,
  );
}
