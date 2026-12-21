# MEMORY — Global News Globe

**Last updated:** 2026-12-21
**Project state:** Phase 1 mock-based walking skeleton implemented and locally verified. Live GDELT acceptance remains blocked by unapproved query/request bounds and unresolved publication timestamp mapping. Phase 2 has not started.

## Current baseline

- Project name: Global News Globe.
- Technical source report: v2.0, dated 2026-12-18.
- Product unit: Event.
- Planned pipeline: GitHub Actions → Python → GDELT/RSS → LLM → Event Registry → JSON storage.
- Planned web: static HTML/CSS/JavaScript + Globe.gl on GitHub Pages.
- History: 7-day default and 30-day extended window.
- No backend service, auth or external DB in MVP.

## Generated documentation

- `docs/research-GlobalNewsGlobe.md`
- `docs/PRD-GlobalNewsGlobe-MVP.md`
- `docs/TechDesign-GlobalNewsGlobe-MVP.md`
- `docs/BUILD_PLAN-GlobalNewsGlobe.md`
- `docs/DECISIONS.md`
- `AGENTS.md`, `REVIEW-CHECKLIST.md`, `agent_docs/*`

## Locked direction

- Keep raw source article data immutable after collection.
- URL normalization + deterministic article IDs.
- Supplementary RSS descriptions match to GDELT records; RSS is not a second article-discovery stream.
- Small LLM batches; initial batch size 30.
- LLM output must be validated independently.
- Persistent event registry with Python-generated IDs.
- Daily JSON canonical; rolling windows/manifest derived.
- Frontend reads static files only.
- Publication timestamps are accepted only from verified, timezone-aware inputs; GDELT observation/seen time is never substituted.
- Phase 1 uses deterministic fixture-based enrichment only and emits a browser-safe projection from canonical daily JSON.

## Blocking/open decisions

See `docs/DECISIONS.md`.

- DECIDED: D-04 source schema, D-07 retention, D-08/D-09 geo policy, D-10 scoring location, D-11 public repository, D-12 Pages publish flow and D-14 fallback.
- PROVISIONAL: D-05 importance formula, D-06 reliability precedence, pipeline failure threshold 20%.
- OPEN/BLOCKING: D-01 provider/model, D-02 source whitelist/relationships, D-03 GDELT live limits, D-13 quota/cost ceiling and exact Phase 8 cron/UTC schedule.

## Implementation progress

- [x] Source report inspected.
- [x] Research findings drafted and external technical references recorded.
- [x] PRD drafted.
- [x] Tech Design drafted.
- [x] Build Plan decomposed into vertical phases.
- [x] Agent instructions and review checklist drafted.
- [x] User review / decision lock. (Phase 0 plan approved.)
- [x] Phase 0 repository bootstrap.
- [x] Phase 1 fixture-based Walking Skeleton and local article-list preview.
- [ ] Controlled live GDELT verification and publication timestamp field mapping (blocked; no live request executed).

## Immediate next step

Phase 1 fixture verification passed locally with Python 3.12.10 and Node.js 22.23.4: 30 Python tests, Ruff lint/format, 4 Vitest tests, frontend lint/build, and npm audit reported zero vulnerabilities. The fixture run produced 1 canonical article, 1 recorded exclusion, and 1 enrichment. The local browser preview rendered the expected list. Live GDELT was not executed. Before claiming Phase 1 fully complete or starting Phase 2, obtain owner approval for the exact live query/request bound and verify a real publication timestamp source; do not map GDELT `seendate` to `published_at`.
