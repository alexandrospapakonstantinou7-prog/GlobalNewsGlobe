# MEMORY — Global News Globe

**Last updated:** 2026-12-18  
**Project state:** Documentation prepared; implementation not started.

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
- [ ] User review / decision lock.
- [ ] Phase 0 repository bootstrap.
- [ ] Phase 1 Walking Skeleton.

## Immediate next step

Review `docs/DECISIONS.md` and approve/revise the blocking choices. After that, ask the coding assistant to read the project docs and produce a Phase 0 plan only. No implementation has been performed by this documentation package.
