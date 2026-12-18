# Testing Strategy — Global News Globe

## Backend test layers

1. Unit: URL normalization, article IDs, query splitting, config validation, enum validation, evidence substring checks, batch partitioning, source grouping, event candidate retrieval.
2. Adapter tests: GDELT response fixtures, RSS fixtures, mocked LLM responses and provider errors.
3. Integration: GDELT fixture through daily JSON; multi-day fixture through Event Registry and rolling windows.
4. Resilience: timeout, rate limit, invalid JSON, partial batch failure, invalid enrichment, interrupted storage and rejected publication.
5. Quality evaluation: fixed 30–50 item ground-truth dataset; primary-country target ≥90%, category target ≥85%.

## Frontend test layers

1. Unit: manifest parsing, data transforms, filters, country-code mapping, event arc rules.
2. Build: Vite production build.
3. Manual: 7d/30d lazy loading, country search, country panel, source links, globe click/hover, mobile layout and no-WebGL fallback.

## Standard commands

```bash
python -m pytest -q
ruff check .
ruff format --check .
npm test --prefix web
npm run lint --prefix web
npm run build --prefix web
```

## Testing policy

- Live network/API calls are not part of the default unit test suite.
- Every external adapter has fixtures/mocks.
- Manual live tests run with explicit test limits and are documented.
- Never claim a test passed unless it was executed and the exit code is known.
