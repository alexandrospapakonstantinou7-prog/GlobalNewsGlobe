# Global News Globe

Global News Globe is a static, personal news-monitoring MVP. Phase 0 provides the
repository foundation and schema contracts; it does not collect data or provide
application features.

## Project documents

1. `docs/PRD-GlobalNewsGlobe-MVP.md`
2. `docs/TechDesign-GlobalNewsGlobe-MVP.md`
3. `docs/BUILD_PLAN-GlobalNewsGlobe.md`
4. `docs/DECISIONS.md`
5. `MEMORY.md`
6. `REVIEW-CHECKLIST.md`

Read `docs/DECISIONS.md` before implementation. Provider/model, source whitelist,
GDELT live limits, scoring rules and quota decisions remain unresolved where so
marked.

## Prerequisites

- Python 3.12 or 3.13
- Node.js 22
- npm

The project targets Python 3.12 and Node 22 for CI.

## Windows setup

PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
npm ci --prefix web
```

If PowerShell script execution is disabled, activate with Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

## Linux setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
npm ci --prefix web
```

## Phase 0 verification

Run these commands from the repository root:

```bash
python -m pytest -q
ruff check .
ruff format --check .
npm ci --prefix web
npm test --prefix web
npm run lint --prefix web
npm run build --prefix web
```

Windows PowerShell can use the same commands after activating the virtual environment.

## Scope

Phase 0 creates Python/frontend tooling and JSON schemas. It does not implement
GDELT, RSS, LLM, event matching, canonical storage, the globe or GitHub Pages
deployment.
