# Design System Console Theme and Accessibility

Applies to `frontend/**` and `DESIGN.md`.

1. **Design Contract Delegation**: Follow `DESIGN.md` using `@buenhyden/design-system` and `@buenhyden/design-tokens` (`desktop` platform, `console` skin, `motion: none`). Keep `frontend/package.json` versions synchronized across both packages.
2. **Accessibility Baseline (WCAG 2.2 AA)**: Interactive hit targets must be at least 44px, all workflows must be operable by keyboard alone, and state must never rely on color alone.
3. **Untrusted Content Isolation**: Markdown rendering for wiki documents executes inside `frontend/src/features/wiki/render.worker.ts` with HTML/script stripping, image-to-alt-name fallback, and visible notation for invisible Unicode characters.
4. **Private Registry Safety**: `frontend/.npmrc` sets `@buenhyden:registry=https://npm.pkg.github.com` and `ignore-scripts=true`. Never commit authentication tokens into `.npmrc`, lockfiles, or CI caches, and never upload build artifacts containing the private design system from this public repository.
