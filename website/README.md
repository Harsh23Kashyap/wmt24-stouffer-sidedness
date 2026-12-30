# website

The study page: a Vite and TypeScript static site.

Live page: https://harsh23kashyap.github.io/wmt24-stouffer-sidedness/

The 30 December layout, accessibility and interaction checks are recorded in `../qa/refresh-2026-12-30.json`, with the captures in `../qa/screenshots/`.

- `index.html`, `404.html`, `src/`: page markup, styles and scripts. `src/main.ts` drives the pair explorer.
- `build/project_data.py`: writes `public/data.json` from `claims.json` and `results/run-1/per_lp.json` (`npm run data`).
- `build/check_projection.py`: compares every field in `dist/data.json` with `claims.json` and `results/run-1/per_lp.json`; exit 1 on any difference (`npm run check`, after a build).
- `tools/check_export.py <file>`: checks a JSON record exported from the pair explorer.
- `UI-SPEC.md`, `palette.json`, `design-entry.json`, `UNSLOP_REVIEW.md`: design notes and the design audit.

Build: `npm ci`, then `npm run build` (output in `dist/`). Preview: `npm run preview` (binds 127.0.0.1). Base path: set `SITE_BASE` before building (default `./`).
