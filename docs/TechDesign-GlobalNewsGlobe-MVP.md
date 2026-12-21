# Tech Design — Global News Globe MVP

**Έκδοση:** 1.0-draft  
**Ημερομηνία:** 18 Δεκεμβρίου 2026  
**Κατάσταση:** Προτεινόμενο τεχνικό baseline — απαιτείται έγκριση των blockers  
**Σχετικό PRD:** `PRD-GlobalNewsGlobe-MVP.md`

## 1. Τεχνική αρχιτεκτονική

### 1.1 Αρχιτεκτονικό σχήμα

```text
GitHub Actions (schedule + workflow_dispatch)
                  |
                  v
         Python Pipeline CLI
                  |
        +---------+----------+
        |                    |
        v                    v
   GDELT DOC API          RSS Feeds
        |                    |
        +---------+----------+
                  v
       Normalize / Deduplicate
                  |
                  v
             LLM Adapter
                  |
                  v
        Article Enrichment JSON
                  |
                  v
       Event Candidate Retrieval
                  |
                  v
       Event Registry + Matching
                  |
                  v
        Validation / Quality Gate
                  |
                  v
       Daily JSON + Rolling Windows
                  |
                  v
       Manifest + Public Data Bundle
                  |
                  v
       Git commit + Pages deployment
                  |
                  v
      Static web app (GitHub Pages)
         / HTML + CSS + JS
         / Globe.gl + Natural Earth
```

### 1.2 Ευθύνες υποσυστημάτων

| Υποσύστημα | Ευθύνη | Δεν κάνει |
|---|---|---|
| Collectors | Ανάκτηση GDELT/RSS και source metadata | AI classification |
| Processing | URL normalization, deduplication, batching, date normalization | Event truth verification |
| AI adapter | Κατηγοριοποίηση, gist, country extraction, attribution και event-match decision | Raw data mutation, persistence, numerical scoring |
| Event registry | Persistent identity και event metadata | Topic tracking UI |
| Validation | Schema, referential integrity, evidence, run quality | Silent repair of bad output |
| Storage | Daily files, registry, windows, manifest | Επιλογή ειδήσεων |
| Web app | Data loading, filters, country exploration, globe | API-key access ή server-side ingestion |
| GitHub Actions | Schedule, secrets, pipeline execution, publication | Business logic |

## 2. Προτεινόμενο stack

### 2.1 Backend / pipeline

| Component | Πρόταση | Αιτιολόγηση |
|---|---|---|
| Runtime | Python 3.12 | Συμβατό και σταθερό baseline για typed Python project |
| HTTP | `requests` | GDELT/RSS retrieval και timeout/retry control |
| RSS parser | `feedparser` | Parsing RSS/Atom feeds |
| Data models | `pydantic` v2 | Typed records και structured validation |
| LLM client | Provider adapter, αρχικά `google-genai` μόνο αν εγκριθεί Gemini | Απομόνωση provider-specific calls |
| Tests | `pytest` | Unit/integration fixtures |
| HTTP mocking | `responses` ή `requests-mock` (διάλεξε ένα στο bootstrap) | Deterministic API tests χωρίς live calls |
| Lint/format | `ruff` | Ενιαίο Python lint και formatting |
| Persistence | JSON files + Git | Δεν απαιτείται external DB |

Η επιλογή Gemini δεν είναι τελική. Υποψήφιο μοντέλο προς αξιολόγηση είναι το `gemini-3.5-flash-lite`. Ο provider και το model ID πρέπει να ρυθμίζονται από config/environment. Ο υπόλοιπος κώδικας καλεί interface, όχι απευθείας provider SDK.

### 2.2 Frontend

| Component | Πρόταση |
|---|---|
| Markup | HTML5 |
| Styling | CSS, responsive layout |
| Application logic | Vanilla JavaScript ES modules |
| Dev/build | Vite |
| Globe | Globe.gl (Three.js dependency handled by Globe.gl) |
| Geographic data | Pinned Natural Earth GeoJSON release |
| Frontend unit tests | Vitest |
| Runtime hosting | GitHub Pages static output |

Δεν προτείνεται React/Vue/Svelte στο MVP. Η διεπαφή έχει περιορισμένο αριθμό views και το vanilla JS μειώνει το runtime complexity. Το Vite χρησιμοποιείται για reproducible build και asset bundling, όχι ως UI framework.

### 2.3 Runtime/build baseline

- Python: `3.12.x`.
- Node.js: `22.x`.
- Package lockfiles: υποχρεωτικά (`pyproject.toml`/lock strategy και `web/package-lock.json`).
- Οι production dependencies να είναι pinned/locked πριν από το πρώτο release.
- Τα GitHub Actions actions να χρησιμοποιούν explicit major version και να αναβαθμίζονται ελεγχόμενα.

## 3. Προτεινόμενη δομή repository

```text
global-news-globe/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── daily_pipeline.yml
├── agent_docs/
│   ├── project_brief.md
│   ├── tech_stack.md
│   └── testing.md
├── config/
│   ├── config.json
│   └── sources.json
├── data/
│   ├── daily/
│   ├── events/
│   │   └── event_registry.json
│   └── windows/
│       ├── window-7.json
│       └── window-30.json
├── docs/
│   ├── research-GlobalNewsGlobe.md
│   ├── PRD-GlobalNewsGlobe-MVP.md
│   ├── TechDesign-GlobalNewsGlobe-MVP.md
│   ├── BUILD_PLAN-GlobalNewsGlobe.md
│   └── DECISIONS.md
├── pipeline/
│   ├── main.py
│   ├── collectors/
│   ├── processing/
│   ├── ai/
│   ├── events/
│   ├── validation/
│   ├── storage/
│   └── utils/
├── prompts/
│   ├── classify_v1.txt
│   └── event_matching_v1.txt
├── schema/
│   ├── article.schema.json
│   ├── enrichment.schema.json
│   ├── daily.schema.json
│   └── event_registry.schema.json
├── tests/
│   ├── fixtures/
│   ├── unit/
│   └── integration/
├── web/
│   ├── public/
│   │   ├── manifest.json
│   │   ├── data/windows/
│   │   └── geo/countries.geojson
│   ├── src/
│   │   ├── main.js
│   │   ├── data/
│   │   ├── globe/
│   │   ├── components/
│   │   └── styles/
│   ├── tests/
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── AGENTS.md
├── MEMORY.md
├── REVIEW-CHECKLIST.md
├── pyproject.toml
└── README.md
```

Η web/public data είναι δημοσιεύσιμο αντίγραφο των rolling windows. Τα canonical daily files και το event registry παραμένουν στο `data/`. Το build/deploy pipeline αντιγράφει μόνο τα αρχεία που χρειάζεται ο browser στο public bundle.

## 4. Data contracts

### 4.1 Source configuration

`config/sources.json`:

```json
{
  "sources": [
    {
      "domain": "example-publisher.com",
      "enabled": true,
      "region": "GLOBAL",
      "rss_url": "https://example-publisher.com/feed.xml",
      "source_class": "INDEPENDENT",
      "ownership_group": "example-ownership-group",
      "syndication_group": null,
      "classification_note": "Illustrative schema entry only",
      "reviewed_at": "2026-12-18"
    }
  ]
}
```

Το schema είναι DECIDED D-04. Επιτρεπτές τιμές `source_class`: `INDEPENDENT`, `STATE_MEDIA`, `WIRE`, `UNKNOWN`. Τα πεδία `ownership_group` και `syndication_group` μειώνουν τον κίνδυνο καταμέτρησης domains της ίδιας ιδιοκτησίας ή του ίδιου πρακτορείου ως ανεξάρτητες πηγές.

Το παράδειγμα domain/feed είναι illustrative μόνο. Το final source whitelist, τα RSS endpoints και οι ownership/syndication relationships παραμένουν OPEN υπό D-02.

### 4.2 Raw article

```json
{
  "article_id": "sha256:<hex>",
  "original_url": "https://example.com/story?utm_source=x",
  "normalized_url": "https://example.com/story",
  "title": "Example article title",
  "domain": "example.com",
  "source_country": null,
  "language": "en",
  "published_at": "2026-12-18T10:30:00Z",
  "image_url": null,
  "rss_description": null,
  "collected_at": "2026-12-18T12:00:00Z"
}
```

- `original_url` διατηρείται όπως παραλήφθηκε.
- `normalized_url` χρησιμοποιείται μόνο για dedup/matching.
- `article_id` = deterministic SHA-256 του normalized URL.
- Η normalization κάνει lowercase το hostname, αφαιρεί fragment και default HTTP/HTTPS port, και αφαιρεί μόνο `utm_*` (case-insensitive), `gclid` και `fbclid`. Όλα τα άλλα query parameters διατηρούνται χωρίς αναδιάταξη ή επιθετική κανονικοποίηση.
- Το `published_at` δέχεται μόνο verified, timezone-aware publication timestamps και κανονικοποιείται σε UTC. Το GDELT `seendate`/observation time δεν χρησιμοποιείται ως publication time. Χωρίς έγκυρο verified publication timestamp, το article record δεν μπαίνει στο canonical `articles`; το run αποθηκεύει μόνο το deterministic `article_id` και τον exclusion reason.
- `source_country` είναι χώρα προέλευσης του μέσου και όχι event country.
- Τα πεδία που μπορεί να απουσιάζουν είναι nullable, όχι guessed.

### 4.3 Enrichment

```json
{
  "article_id": "sha256:<hex>",
  "category": "GEOPOLITICS_DEFENSE",
  "gist": "Short description of the reported development.",
  "primary_country": "TR",
  "involved_countries": ["TR", "DE", "FR"],
  "geo_scope": "BILATERAL",
  "attribution": "CLAIM",
  "event_id": null,
  "evidence": "Exact phrase from the input title or RSS description",
  "summary_basis": "RSS_DESCRIPTION",
  "context_level": "MEDIUM"
}
```

Το schema πρέπει να επιβάλει:

- Category enum: `POLITICS`, `GEOPOLITICS_DEFENSE`, `ECONOMY_MARKETS`, `ENERGY`, `TECHNOLOGY`, `CLIMATE_ENVIRONMENT`, `SOCIETY`, `OTHER`.
- Geo scope enum: `LOCAL`, `BILATERAL`, `REGIONAL`, `GLOBAL`.
- Attribution enum: `FACT`, `CLAIM`, `OPINION`.
- Summary basis enum: `TITLE_ONLY`, `RSS_DESCRIPTION`, `ARTICLE_CONTENT` (το τελευταίο reserved μέχρι να μπει νόμιμη full-text πηγή).
- Context enum: `LOW`, `MEDIUM`, `HIGH`.
- `primary_country` nullable.
- `involved_countries` μόνο ουσιαστικά εμπλεκόμενες οντότητες.
- `evidence` substring του input που παραδόθηκε στο LLM.
- Το model δεν επιστρέφει title, URL, domain ή dates.

Το `event_id` στο output του model δεν θεωρείται authoritative. Το event matching layer το επιβεβαιώνει/αναθέτει και έπειτα ενημερώνει το enrichment record.

### 4.4 Event registry

```json
{
  "schema_version": "1.0",
  "events": [
    {
      "event_id": "eu-turkey-summit-2026",
      "canonical_title": "EU-Turkey Summit",
      "first_seen": "2026-12-16",
      "last_seen": "2026-12-18",
      "countries": ["TR", "DE", "FR"],
      "keywords": ["EU", "Turkey", "summit"],
      "status": "active",
      "topic_id": null
    }
  ]
}
```

Τα IDs δημιουργούνται στο Python layer με deterministic collision-safe strategy. Τα παλιά events δεν διαγράφονται αμέσως και αποκτούν `active`/`inactive` status.

### 4.5 Daily file

```json
{
  "schema_version": "1.0",
  "run": {
    "run_id": "<uuid>",
    "started_at": "2026-12-18T11:00:00Z",
    "finished_at": "2026-12-18T11:04:00Z",
    "model_id": "<configured-model-id>",
    "prompt_version": "classify_v1",
    "schema_version": "1.0",
    "article_count": 120,
    "enriched_count": 116,
    "rejected_count": 4,
    "rejections": [
      {
        "article_id": "sha256:<hex>",
        "reason": "invalid_enrichment"
      }
    ],
    "excluded_count": 1,
    "exclusions": [
      {
        "article_id": "sha256:<hex>",
        "reason": "missing_verified_publication_timestamp"
      }
    ],
    "failed_batches": 0,
    "status": "success"
  },
  "articles": [],
  "enrichment": []
}
```

`articles` και `enrichment` συνδέονται με `article_id`. Raw articles παραμένουν διαθέσιμα ακόμη κι όταν το enrichment τους απορριφθεί.

### 4.6 Manifest και static data API

Manifest response:

```json
{
  "schema_version": "1.0",
  "last_updated": "2026-12-18T12:00:00Z",
  "available_days": 30,
  "default_window": 7,
  "windows": {
    "7d": "data/windows/window-7.json",
    "30d": "data/windows/window-30.json"
  }
}
```

Browser-facing static GET resources:

| Method | Path | Purpose |
|---|---|---|
| GET | `./manifest.json` | Διαθέσιμα windows, last updated |
| GET | `./data/windows/window-7.json` | Default dataset |
| GET | `./data/windows/window-30.json` | Extended dataset, lazy-loaded |
| GET | `./geo/countries.geojson` | Country polygons |

Δεν υπάρχει write endpoint ή browser-to-LLM request στο MVP.

## 5. External service interfaces

### 5.1 GDELT adapter

Input: explicitly supplied single-query parameters (`query`, `max_records`, `sort`, `timespan`, `timeout`). No production values or publisher restrictions are assumed by the Phase 1 collector.
Output: normalized list of raw candidate article records + collection metadata.

Η raw GDELT response μεταφράζεται σε εσωτερικό `RawArticle` model στο adapter. Το υπόλοιπο pipeline δεν εξαρτάται από τα ακριβή field names του provider response.

Το live response timestamp mapping δεν έχει επαληθευτεί. Ο adapter δεν μετατρέπει `seendate` σε `published_at`; χωρίς ανεξάρτητη verified timestamp input, το record εξαιρείται και καταγράφεται ο λόγος. Τα Phase 1 fixtures χρησιμοποιούν ξεχωριστά, ρητά fixture timestamp metadata και δεν τεκμηριώνουν GDELT API field mapping. Live GDELT εκτέλεση παραμένει blocked μέχρι owner approval του query/request bound και επαλήθευση timestamp source.

### 5.2 RSS adapter

Input: configured RSS URL.  
Output: normalized feed entries με URL, description, published date όπου υπάρχει.

RSS matching γίνεται με normalized URL. RSS-only entries δεν εισάγονται ως independent article.

### 5.3 LLM adapter

Προτεινόμενο interface:

```python
class LLMProvider(Protocol):
    def enrich_articles(self, articles: list[ArticleInput]) -> list[ArticleEnrichment]: ...
    def match_event(
        self, article: ArticleInput, candidates: list[EventCandidate]
    ) -> EventMatchDecision: ...
```

Ο provider adapter αναλαμβάνει authentication, request serialization, timeout, provider-specific structured output και token usage. Τα retries orchestration και validation παραμένουν σε κοινό pipeline layer.

Στο Phase 1 υλοποιείται μόνο deterministic fixture-backed mock enrichment. Δεν προστίθεται provider SDK, API key ή πραγματική LLM κλήση.

### 5.4 Phase 1 browser projection

Το Phase 1 δημιουργεί το canonical daily JSON κάτω από `data/daily/` και από αυτό παράγει `web/public/data/daily/latest.json` για το τοπικό static preview. Η projection περιέχει μόνο `title`, `domain`, `published_at`, `gist`, `category` και `source_url`. Δεν περιλαμβάνει raw RSS descriptions, article IDs, normalized URLs ή run internals. Δεν αποτελεί rolling window, manifest ή production deployment artifact.

### 5.5 GitHub storage/deploy

- Checkout repository στο Actions runner.
- Γράψιμο σε temporary/staging paths.
- File/schema/run-level validation.
- Atomic replace των canonical files.
- Commit μόνο των επιτρεπόμενων generated data paths.
- Δημιουργία static public data bundle.
- GitHub Pages deployment στο ίδιο workflow run, ώστε το deployment να μη βασίζεται σε νέο workflow triggered από `GITHUB_TOKEN` push.

## 6. Pipeline sequence

### 6.1 Phase 1 implemented slice

Fixture GDELT response → explicit verified-timestamp fixture metadata → conservative URL normalization/deduplication → deterministic mock enrichment → schema and evidence validation → canonical daily JSON and exclusion reasons → browser-safe list projection. The Phase 1 CLI exposes fixture execution only; live collection remains blocked.

1. Load and validate config.
2. Read active source whitelist.
3. Generate geographical query groups.
4. Split queries based on URL-encoded length.
5. Fetch GDELT results with timeouts and bounded retries.
6. Parse/normalize raw candidates.
7. Match supplementary RSS descriptions.
8. Normalize URLs and deduplicate deterministically.
9. Create batches (`BATCH_SIZE=30` initial setting).
10. Call LLM adapter.
11. Validate output per article and batch.
12. Retrieve event candidates and decide event continuity.
13. Update event registry in staging.
14. Compute deterministic importance/reliability only after approved rules exist.
15. Create daily JSON.
16. Rebuild rolling windows from canonical daily files.
17. Validate all derived files and manifest.
18. Publish canonical data and build public bundle.
19. Commit data changes and deploy Pages.
20. Emit run summary and quality metrics.

## 7. Validation rules

### File-level
- Valid JSON.
- Required keys and types.
- Schema version.
- Required run metadata.
- No partial artifact publication.

### Article-level
- `article_id` exists in raw set.
- Unique ID.
- Enum membership.
- Valid ISO country/special entity codes.
- Evidence exists in source input.
- No unexpected model fields.
- `gist` maximum 25 words.

### Run-level
- Total, enriched, rejected, excluded and failed-batch counters reconcile.
- Excluded records are absent from canonical `articles`; each exclusion has a unique article ID and reason.
- Configured failure ratio threshold remains undecided; 20% is documented only as a PROVISIONAL candidate.
- If threshold is exceeded, run marked degraded/failed and manifest not advanced.

Το 20% είναι ΜΟΝΟ PROVISIONAL candidate. Δεν ισχύει ως approved production threshold μέχρι fixture/run evidence και owner approval.

## 7.1 Retention and publication semantics

- Τα canonical `data/daily/*.json` κρατούνται για τις τελευταίες 30 ημερολογιακές ημέρες UTC.
- Το `event_registry.json` κρατά compact event metadata και IDs πέρα από το 30ήμερο χωρίς ολόκληρα άρθρα.
- Τα 7d/30d windows και το manifest είναι derived και ανακατασκευάζονται από τα retained daily files.
- Η διαγραφή παλιών registry entries δεν απαιτείται στο v1· παλιές εγγραφές μπορούν να μπουν σε `inactive`.

## 8. Importance and reliability calculation

Η θέση υπολογισμού είναι DECIDED D-10: το Python υπολογίζει importance/reliability κατά τη δημιουργία των rolling windows/public bundle και ο browser καταναλώνει έτοιμες τιμές.

Τα D-05/D-06 παραμένουν PROVISIONAL. Η αρχική αναφορά ορίζει τα χαρακτηριστικά εισόδου, αλλά το τελικό τύπο, οι βάρη και το precedence ruleset απομένουν candidate-only μέχρι fixture validation και ρητή έγκριση.

Πριν από implementation του scoring πρέπει να εγκριθούν:

- Independence grouping (publisher ownership, wire/syndication origin).
- Weighting of independent sources, distinct domains, geographic diversity and trend.
- Scale/normalization of score.
- Thresholds and precedence for `CONFIRMED`, `SINGLE_SOURCE`, `STATE_MEDIA`, `LOW_COVERAGE`.

Η πρωταρχική importance έκφραση και reliability precedence στο D-05/D-06 χρησιμοποιούνται μόνο ως πρώτα υποθέμενα candidates. Δεν θεωρούνται approved μέχρι να περάσουν τα απαιτούμενα fixture tests.

## 9. Geographic data policy

- DECIDED D-08: χρησιμοποιείται Natural Earth `Admin 0 – Countries`, έκδοση `5.1.1`, scale `110m`.
- Mapping από event country codes σε GeoJSON feature IDs.
- DECIDED D-09: οι ειδικές οντότητες `EU` και `INT` δεν αντιστοιχούν σε country polygons.
- DECIDED D-09: το `XK` είναι Kosovo alias μόνο όταν υπάρχει matching feature στο pinned dataset· αλλιώς μένει unmapped/special entity χωρίς αυθαίρετο polygon.
- Territories ακολουθούν τα features/codes του pinned dataset. Δεν γίνεται χειροκίνητη αλλαγή συνόρων ανά event.
- DECIDED D-14: χωρίς WebGL εφαρμόζεται list-first country search/selection fallback. Δεν υλοποιείται δεύτερος πλήρης 2D map engine στο MVP.
- Σε event με 2–4 χώρες δημιουργούνται arcs από `primary_country` προς τις άλλες.
- Σε event με >4 χώρες δεν δημιουργούνται arcs.
- `GLOBAL` δεν προσπαθεί να δημιουργήσει fictitious country polygon.

## 10. Security and privacy

- `LLM_API_KEY` μόνο σε GitHub Actions Secrets.
- GitHub `GITHUB_TOKEN` με ελάχιστα permissions.
- Καμία API κλήση από browser προς LLM.
- Κανένα secret σε committed config, logs, fixture ή frontend bundle.
- D-13: μέχρι account quota verification και explicit approval δεν γίνεται paid LLM usage. Εφαρμόζονται configurable limits σε articles/run, batches, output tokens και retries.
- Σε quota/cost failure σταματά το AI stage, τα raw inputs διατηρούνται και δεν δημοσιεύεται invalid/partial window.
- Τα article titles/RSS descriptions θεωρούνται untrusted input. Το LLM prompt πρέπει να τα αντιμετωπίζει αποκλειστικά ως δεδομένα και όχι ως οδηγίες.
- Τα RSS descriptions/titles αποθηκεύονται και παρουσιάζονται σύμφωνα με terms και copyright constraints· δεν γίνεται full-article republication.

## 11. Testing strategy and commands

### Python

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q
ruff check .
ruff format --check .
```

### Frontend

```bash
npm ci --prefix web
npm test --prefix web
npm run lint --prefix web
npm run build --prefix web
```

### Manual checks

- Local dev server and first page load.
- Default 7d request; lazy 30d request.
- Country search and click behavior.
- Country panel and source links.
- Single/multi/global event visualization.
- Mobile viewport and no-WebGL fallback.
- Actions `workflow_dispatch` with test config.
- Check that published manifest advances only after successful run.

Οι παραπάνω εντολές είναι το συμβατικό interface που πρέπει να υλοποιήσει το bootstrap. Δεν έχουν εκτελεστεί ακόμη επειδή το repository δεν περιέχει κώδικα.

## 12. Deployment design

- `ci.yml`: on push/pull request, run Python tests/lint and frontend tests/build.
- `daily_pipeline.yml`: schedule once per 24h and `workflow_dispatch`; run pipeline; validate; update files; build public data; deploy Pages in same workflow.
- Scheduled run maintains 24-hour cadence. The exact cron expression and UTC execution time remain OPEN until Phase 8 and must remain configurable.
- When the schedule is set in Phase 8, it should avoid peak-hour congestion where practical, but no exact time is approved yet.
- If the repository is public and remains inactive for long periods, monitor scheduled-workflow enabled status.
- Do not depend on a push performed using `GITHUB_TOKEN` to start another workflow.

## 13. Known technical risks

| Risk | Mitigation |
|---|---|
| GDELT query/result limits | Configurable splitting, fixtures, bounded retries, collection metrics |
| Biased geographic coverage | Multiple query groups, source registry, coverage dashboard |
| LLM hallucination | Evidence substring, null on uncertainty, strict enums, ground truth |
| Event over-merging | Candidate retrieval, uncertain state, human-reviewed fixtures |
| Source syndication counted as independent | Publisher/syndication registry |
| GitHub Actions schedule delay | Off-hour schedule, freshness indicator, manual dispatch |
| LLM quota/cost drift | Token accounting, batch cap, model config, usage checks |
| GeoJSON geopolitical mismatch | Pinned release and explicit mapping policy |
| Git-token push doesn't trigger deployment | Deploy Pages from the pipeline workflow itself |

## Handoff Context

- **Architecture:** scheduled Python data pipeline + static browser app.
- **No server backend or external DB** in MVP.
- **Canonical data:** daily JSON and event registry.
- **Derived artifacts:** 7d/30d windows and manifest.
- **LLM:** adapter interface; exact provider/model is a blocking decision.
- **Frontend:** vanilla JS ES modules + Globe.gl + Vite static build.
- **Country data:** pinned Natural Earth GeoJSON 5.1.1 / 110m with DECIDED D-09 mapping and D-14 list-first fallback.
- **Scoring:** deterministic Python calculation under D-10; formula/thresholds D-05/D-06 remain PROVISIONAL.
- **Repository:** public under D-11; one-workflow Pages deployment under D-12.
- **Deployment:** GitHub Actions and GitHub Pages; scheduled workflow must include Pages deploy step or an explicitly approved alternate flow.
- **Implementation state:** not started.

```json
{
  "project": "Global News Globe",
  "slug": "global-news-globe",
  "document": "TechDesign",
  "version": "1.0-draft",
  "status": "review_required",
  "python": "3.12.x",
  "node": "22.x",
  "backend": ["requests", "feedparser", "pydantic"],
  "frontend": ["vanilla-js-es-modules", "vite", "globe.gl", "vitest"],
  "tests": ["pytest", "vitest"],
  "llm_provider": "pending_benchmark",
  "source_whitelist": "open",
  "gdelt_limits": "live_test_required",
  "scoring": "provisional",
  "llm_quota": "open",
  "cron_utc": "open_until_phase_8",
  "pipeline_failure_threshold": "provisional_20_percent",
  "storage": "git_json_files",
  "hosting": "github_pages",
  "implementation_started": false
}
```
