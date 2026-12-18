# Tech Stack — Global News Globe

## Proposed baseline

- Python 3.12 pipeline.
- `requests` for GDELT/network requests.
- `feedparser` for RSS/Atom.
- `pydantic` v2 for typed models and validation.
- Provider-neutral LLM adapter; Gemini Flash-Lite is a candidate, exact model pending benchmark.
- `pytest` + one HTTP mocking library (`responses` or `requests-mock`) for backend tests.
- `ruff` for Python lint/format.
- Vanilla JS ES modules + HTML5 + CSS.
- Vite for frontend development/build.
- Globe.gl for 3D globe; Three.js is consumed through Globe.gl.
- Vitest for frontend unit tests.
- Natural Earth GeoJSON with pinned version/scale.
- GitHub Actions for CI and daily pipeline; GitHub Pages for static hosting.

## Architectural constraints

- No server backend or external database in MVP.
- Daily JSON + event registry are canonical persistence.
- Rolling windows and manifest are derived.
- No secrets in browser.
- Provider-specific LLM code must remain behind an adapter.
- Scoring logic must be deterministic and specified before coding.

## Build outputs

- Python package/CLI from repository root.
- Frontend production output in `web/dist/`.
- Public manifest/windows copied into Vite `web/public/` before build.
