# Next Step — Coding Assistant Prompts

Use this after placing the documentation pack in the actual `global-news-globe` repository and opening that folder in the coding assistant.

## Prompt 1 — Plan mode, no code

```text
Read AGENTS.md, MEMORY.md, REVIEW-CHECKLIST.md, docs/PRD-GlobalNewsGlobe-MVP.md, docs/TechDesign-GlobalNewsGlobe-MVP.md, docs/BUILD_PLAN-GlobalNewsGlobe.md, and docs/DECISIONS.md.

Do not write or modify code yet.

1. Inspect the existing repository and compare it with the documented target structure.
2. Identify contradictions, missing information, and any decision marked BLOCKING.
3. Do not invent answers for unresolved product or architecture decisions.
4. Propose the smallest complete plan for Phase 0 only.
5. List every file that Phase 0 would create or change and explain why.
6. List dependencies and exact verification commands.
7. Map each Phase 0 acceptance criterion to a test or manual check.
8. State what is explicitly outside Phase 0.

Stop after presenting the plan. Wait for my approval. Do not edit files.
```

## Prompt 2 — Implement one approved phase

After approving the plan, use this prompt for Phase 0. Reuse it for later phases by changing the phase number.

```text
Implement only the approved Phase 0 plan in docs/BUILD_PLAN-GlobalNewsGlobe.md.

Before editing, show the exact file list and confirm it matches the approved plan. Do not add files or features outside that scope.

Follow AGENTS.md, the PRD, Tech Design, Decision Register and REVIEW-CHECKLIST.md. Do not guess unresolved decisions. If a blocking decision remains unresolved, stop before implementing the affected part and report the blocker.

When implementation is complete:
1. Run the exact tests, lint and build commands required for this phase.
2. Report each command and its actual pass/fail result.
3. List manual checks that I must perform and their expected outcomes.
4. Update MEMORY.md with what changed, test results, open issues and the next step.
5. Do not start the next phase.
6. Do not claim that a live API, deployment or browser flow was verified unless it was actually exercised.
```

## Recovery prompt when the agent drifts

```text
Stay within the current approved phase and the PRD non-goals. Do not add features, refactor unrelated modules, change the architecture, or proceed to another phase. Revert out-of-scope changes and report the remaining work for the current phase only.
```
