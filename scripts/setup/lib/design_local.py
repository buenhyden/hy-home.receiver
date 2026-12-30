#!/usr/bin/env python3
"""What bootstrap writes for a project whose design system is not the default one.

With `none` the project gets one small file of design values, and its first screen reads
it: the browser's own colors on the web, two plain palettes on Expo. With `other` the
packages the intake names join the package.json. `project_intake.py` imports this module.
Stdlib only.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import json_layout  # noqa: E402 - scripts/lib module

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

WEB_TOKENS = "src/styles/tokens.css"
APP_TOKENS = "src/tokens.ts"
STYLESHEET = """\
/* The one place for design values. Screens use these names, never a value. */
:root {
  color-scheme: light dark;
  --color-text: CanvasText;
  --color-surface: Canvas;
  --color-border: color-mix(in srgb, CanvasText 60%, Canvas);
  --color-accent: LinkText;
  --color-on-accent: Canvas;
  --font-body: system-ui, sans-serif;
  --font-size-small: 0.875rem;
  --font-size-body: 1rem;
  --font-size-title: 1.5rem;
  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 1rem;
  --space-4: 2rem;
  --radius: 0.375rem;
  --target-size: 1.5rem;
}

body {
  margin: 0;
  color: var(--color-text);
  background: var(--color-surface);
  font-family: var(--font-body);
  font-size: var(--font-size-body);
  line-height: 1.5;
}

:focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 2px;
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    scroll-behavior: auto !important;
    transition-duration: 0.01ms !important;
  }
}
"""
PALETTES = """\
/** The one place for design values. Screens use these names, never a value. */
const light = {
  text: "#1a1a1a",
  surface: "#ffffff",
  border: "#767676",
  accent: "#0b57d0",
};
const dark = {
  text: "#f2f2f2",
  surface: "#121212",
  border: "#8c8c8c",
  accent: "#a8c7fa",
};

export const space = { small: 8, medium: 16, large: 32 };
export const fontSize = { small: 14, body: 16, title: 24 };

export function colors(scheme: string | null | undefined) {
  return scheme === "dark" ? dark : light;
}
"""
APP = """\
import { Text, useColorScheme, View } from "react-native";
import { greet } from "./index";
import { colors, fontSize, space } from "./tokens";

export default function App() {
  const color = colors(useColorScheme());
  return (
    <View
      style={{
        flex: 1,
        justifyContent: "center",
        padding: space.medium,
        backgroundColor: color.surface,
      }}
    >
      <Text style={{ color: color.text, fontSize: fontSize.body }}>
        {greet("{{package}}")}
      </Text>
    </View>
  );
}
"""
LINK = '<link rel="stylesheet" href="/src/styles/tokens.css" />'


def _folders(planned: dict[str, str | bytes]) -> list[str]:
    """The planned package folders that npm installs, as path prefixes."""
    name = "package.json"
    return sorted(
        p[: -len(name)] for p in planned if p == name or p.endswith(f"/{name}")
    )


def tokens_path(planned: dict[str, str | bytes]) -> str | None:
    """The file of design values among the planned files."""
    return next(
        (p for p, body in sorted(planned.items()) if body in (STYLESHEET, PALETTES)),
        None,
    )


def _values(files: dict[str, str | bytes], package: str) -> None:
    """Add the values and make each planned first screen read them."""
    for folder in _folders(files):
        layout, page, app = (
            folder + x for x in ("src/app/layout.tsx", "index.html", "src/App.tsx")
        )
        if layout in files:
            files[layout] = f'import "../styles/tokens.css";\n\n{files[layout]}'
            # The type check runs before Next.js writes its own declarations.
            files[f"{folder}src/css.d.ts"] = 'declare module "*.css";\n'
        elif page in files:
            files[page] = str(files[page]).replace("</title>", f"</title>\n    {LINK}", 1)
        elif app in files:
            files[folder + APP_TOKENS] = PALETTES
            files[app] = APP.replace("{{package}}", package)
            manifest = f"{folder}app.json"
            body = json.loads(files[manifest])
            body["expo"]["userInterfaceStyle"] = "automatic"
            files[manifest] = json_layout.layout(body)
            continue
        else:
            continue
        files[folder + WEB_TOKENS] = STYLESHEET


def dress(
    planned: dict[str, str | bytes], project: dict, package: str
) -> dict[str, str | bytes]:
    """The planned files with what the project's choice of a design system adds."""
    design = project.get("design") or {}
    files = dict(planned)
    if design.get("system") == "none":
        _values(files, package)
    packages = (design.get("other") or {}).get("packages") or []
    if packages:
        shown = [p.strip("/") + "/" for p in design["workspace_paths"]]
        folders = [
            f
            for f in _folders(files)
            if not f or any(path.startswith(f) or f.startswith(path) for path in shown)
        ]
        if len(folders) != 1:
            raise ValueError(
                "project.design.other.packages: the user interface folders name"
                f" {len(folders)} packages, not one"
            )
        manifest = f"{folders[0]}package.json"
        body = json.loads(files[manifest])
        added = dict(item.rsplit("@", 1) for item in packages)
        groups = ("dependencies", "devDependencies")
        if taken := sorted(set(added) & {n for g in groups for n in body.get(g, {})}):
            raise ValueError(
                "project.design.other.packages would replace what the stack installs: "
                + ", ".join(taken)
            )
        body["dependencies"] = dict(
            sorted({**body.get("dependencies", {}), **added}.items())
        )
        files[manifest] = json_layout.layout(body)
    return files
