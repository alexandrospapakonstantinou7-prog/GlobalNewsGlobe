# Build Plan — Global News Globe

**Έκδοση:** 1.0-draft  
**Σχετικό PRD:** `PRD-GlobalNewsGlobe-MVP.md`  
**Σχετικό Tech Design:** `TechDesign-GlobalNewsGlobe-MVP.md`  
**Κανόνας:** μία φάση κάθε φορά· plan → approval → implementation → automated checks → manual check → commit.

## Κανόνες εκτέλεσης

- Ο coding agent δεν γράφει κώδικα πριν παρουσιάσει σχέδιο και λίστα αρχείων για την τρέχουσα φάση.
- Δεν υλοποιεί περισσότερες από μία φάσεις σε ένα task.
- Δεν εισάγει features εκτός MVP ή αλλαγές αρχιτεκτονικής χωρίς έγκριση.
- Δεν αλλάζει raw article data μέσω LLM.
- Δεν προσθέτει credentials σε κώδικα ή config.
- Κάθε φάση ολοκληρώνεται με tests, lint, build όπου ισχύει, manual acceptance και καθαρό Git commit.
- Σε αποτυχία, διορθώνει μόνο εντός του scope της ίδιας φάσης.

## Phase 0 — Repository Foundation and Decision Lock

**Στόχος:** επαναλήψιμο περιβάλλον ανάπτυξης και κλειδωμένες τεχνικές αποφάσεις.

**Παραδοτέα:**
- Repository skeleton σύμφωνα με το Tech Design.
- `pyproject.toml`, `web/package.json`, lockfiles και `.gitignore`.
- Config skeleton και JSON schemas.
- `ci.yml` με Python/Frontend checks.
- README και οδηγίες setup.
- Επιλογή LLM provider/model μετά από benchmark 30–50 άρθρων ή καταγραφή ρητής απόφασης να παραμείνει προσωρινά mock-only.
- Εγκεκριμένες αποφάσεις από `docs/DECISIONS.md`.
- D-04/D-07/D-08/D-09/D-10/D-11/D-12/D-14 χρησιμοποιούνται ως βασικό approved baseline.
- D-01/D-02/D-03/D-05/D-06/D-13 και οι καθηλωμένες candidate επιλογές 20%/cron διατηρούν ακριβώς το status του decision register.

**Αρχεία που πιθανότατα αγγίζει:** `.github/workflows/ci.yml`, `pyproject.toml`, `web/package.json`, `web/vite.config.js`, `.gitignore`, `config/`, `schema/`, `README.md`.

**Acceptance criteria:**
- Νέο clone μπορεί να εγκατασταθεί με τις οδηγίες.
- Python tests και frontend tests εκτελούνται.
- Lint και frontend build περνούν.
- Δεν υπάρχουν πραγματικά API keys.
- Οι enums/required fields των schema συμφωνούν με το PRD.
- Τα blocking decisions έχουν status `approved` ή παραμένουν ρητά blocking χωρίς να αρχίσει το επόμενο phase.
- Δεν θεωρούνται DECIDED οι candidate τιμές D-05/D-06, το 20% failure threshold ή οποιοδήποτε cron/UTC schedule.

**Verification:** `python -m pytest -q`, `ruff check .`, `ruff format --check .`, `npm ci --prefix web`, `npm test --prefix web`, `npm run lint --prefix web`, `npm run build --prefix web`.

**Definition of Done:** καθαρό setup από νέο clone, CI πράσινο και καμία ανοιχτή απόφαση που απαιτείται για Phase 1.

## Phase 1 — Walking Skeleton: GDELT to Web List

**Στόχος:** πρώτη πραγματική end-to-end ροή χωρίς πλήρη γεωγραφική κάλυψη ή 3D globe.

**Λειτουργικό slice:** ένα GDELT query → μικρό σύνολο άρθρων → normalization/dedup → ένα LLM batch → validation → ημερήσιο JSON → απλή web list.

**Αρχεία που πιθανότατα αγγίζει:** `pipeline/main.py`, `pipeline/collectors/gdelt.py`, `pipeline/processing/normalization.py`, `pipeline/processing/deduplication.py`, `pipeline/ai/client.py`, `pipeline/ai/enrichment.py`, `pipeline/validation/article_validator.py`, `pipeline/storage/daily_writer.py`, `schema/`, `web/src/`, `web/public/`.

**Acceptance criteria:**
- Το pipeline εκτελεί ένα μικρό query και καταγράφει run metadata.
- Δημιουργείται deterministic `article_id`.
- Duplicate URLs συμπτύσσονται.
- LLM output περνά από validation.
- Μπορεί να χρησιμοποιηθεί deterministic mock LLM ενώ D-01/D-13 παραμένουν unresolved.
- Raw fields παραμένουν αμετάβλητα.
- Daily JSON έχει `run`, `articles`, `enrichment`.
- Η web list διαβάζει το παραγόμενο JSON και εμφανίζει τίτλο, domain, δημοσίευση, gist/category και source link.
- Χωρίς API key, δοκιμές γίνονται με deterministic mock fixture και δεν αποτυγχάνει όλο το test suite.

**Verification:** unit/integration tests με GDELT fixture και mocked LLM, ένα ελεγχόμενο live run, frontend build, manual browser inspection.

**Definition of Done:** το slice εκτελείται από άκρη σε άκρη και επαναλαμβάνεται χωρίς διπλότυπα.

## Phase 2 — Full Collection: Whitelist, Query Splitting and RSS

**Στόχος:** αξιόπιστη και ελεγχόμενη συλλογή από το επιλεγμένο source whitelist.

**Λειτουργικό slice:** config whitelist → query groups → split by encoded URL length → GDELT queries → RSS match → normalized deduplicated dataset.

**Αρχεία:** `config/sources.json`, `config/config.json`, `pipeline/collectors/`, `pipeline/processing/`, `tests/fixtures/`.

**Acceptance criteria:**
- Disabled/unknown domains δεν περνούν στο canonical dataset.
- Query splitter δεν υπερβαίνει το configurable encoded URL limit.
- Η γεωγραφική κατανομή δημιουργεί διακριτά query groups.
- Το final whitelist και οι ownership/syndication relationships ακολουθούν αποκλειστικά D-02/D-04 και δεν επινοούνται.
- Τα RSS descriptions εμπλουτίζουν μόνο matching GDELT articles.
- RSS-only records δεν δημιουργούν νέα article entities.
- Timeout/rate-limit failures έχουν bounded retries και logged outcome.
- Το ίδιο input δημιουργεί το ίδιο ordered/deduplicated dataset.

**Verification:** `pytest` για query splitting, URL normalization, RSS matching, retries· controlled live query και χειροκίνητος έλεγχος sample records.

**Definition of Done:** συλλογή από όλες τις εγκεκριμένες πηγές με traceable counts και χωρίς duplicate articles.

## Phase 3 — AI Enrichment Quality and Batch Reliability

**Στόχος:** επεξεργασία πολλών άρθρων με ελεγμένη δομή και μετρημένη ποιότητα.

**Λειτουργικό slice:** clean article dataset → batches των 30 (configurable) → structured LLM output → per-article validation → retry failed batch → enrichment metrics.

**Αρχεία:** `pipeline/ai/`, `pipeline/validation/`, `prompts/classify_v1.txt`, `schema/enrichment.schema.json`, `tests/fixtures/ground_truth.json`.

**Acceptance criteria:**
- Κάθε batch έχει ID, model ID, prompt version, input IDs και outcome.
- Αποτυχία batch δεν ακυρώνει επιτυχημένα batches.
- Άρθρο με invalid enrichment κρατά το raw record.
- `evidence` είναι ακριβές substring του input.
- Όλα τα enums και nullable fields ελέγχονται.
- Ground truth 30–50 items πετυχαίνει ≥90% primary-country accuracy και ≥85% category accuracy.
- Το benchmark χρησιμοποιεί approved ground-truth flow και δεν επιτρέπει paid fallback σύμφωνα με D-13.
- Καταγράφονται token usage και model/provider metadata χωρίς secrets.

**Verification:** pytest για schema/edge cases/retries, benchmark report στο ίδιο ground-truth set, manual review τυχαίων outputs.

**Definition of Done:** τα παραπάνω accuracy thresholds επιτυγχάνονται ή το μοντέλο απορρίπτεται και επιστρέφει σε provider-selection decision.

## Phase 4 — Event Intelligence and Persistent IDs

**Στόχος:** διατήρηση ταυτότητας γεγονότων σε διαφορετικές ημέρες.

**Λειτουργικό slice:** validated enrichment → candidate retrieval → match/new/uncertain decision → Python-generated event ID → registry update.

**Αρχεία:** `pipeline/events/`, `pipeline/ai/event_matching.py`, `data/events/event_registry.json`, `prompts/event_matching_v1.txt`, `schema/event_registry.schema.json`.

**Acceptance criteria:**
- Candidate retrieval χρησιμοποιεί χώρες, keywords, category, text similarity και χρονική απόσταση.
- Δεν συγκρίνει κάθε άρθρο με όλο το ιστορικό registry.
- Ambiguous cases δεν συγχωνεύονται αυθαίρετα.
- Τα event IDs δημιουργούνται/ελέγχονται από Python.
- Event και topic παραμένουν ξεχωριστές έννοιες.
- Replay του ίδιου input δεν δημιουργεί επιπλέον events.
- Τα `first_seen`, `last_seen`, countries, keywords και status ενημερώνονται σωστά.

**Verification:** fixtures για same-event, related-but-different-event, uncertain match και replay/idempotency.

**Definition of Done:** event continuity tests περνούν σε multi-day fixtures και δεν εμφανίζεται duplicate event σε επανεκτέλεση.

## Phase 5 — Canonical Storage, Windows and Manifest

**Στόχος:** δημοσίευση έγκυρων και αναδημιουργήσιμων datasets.

**Λειτουργικό slice:** daily raw+enrichment+run → validated registry → daily JSON → rolling windows 7/30 → manifest → staged publication.

**Αρχεία:** `pipeline/storage/`, `data/daily/`, `data/events/`, `data/windows/`, `web/public/manifest.json`, schemas.

**Acceptance criteria:**
- Daily files ακολουθούν schema και naming convention `YYYY-MM-DD.json`.
- Το registry και το αντίστοιχο daily file δημοσιεύονται συνεκτικά.
- Τα 7d/30d windows ανακατασκευάζονται μόνο από daily canonical files.
- Τα canonical daily αρχεία περιορίζονται στις τελευταίες 30 ημερολογιακές ημέρες UTC· το compact event registry διατηρεί IDs/metadata πέρα από το 30ήμερο.
- Manifest δείχνει τα σωστά window paths και last successful update.
- Failure threshold: το 20% παραμένει ΜΟΝΟ PROVISIONAL candidate και δεν αποτελεί production acceptance rule. Δεν προωθείται manifest για invalid/failed run σύμφωνα με το validation gate, χωρίς σκληρό 20% threshold πριν υπάρξουν pipeline evidence και owner approval.
- Temporary files δεν εκτίθενται ως τελικά artifacts.
- Rerun της ίδιας ημέρας είναι idempotent.

**Verification:** pytest με 30 ημερήσια fixtures, invalid file, interrupted write και failed commit simulation.

**Definition of Done:** όλα τα canonical και derived files είναι schema-valid και reproducible.

## Phase 6 — Functional Frontend: Country and Event Exploration

**Στόχος:** χρήσιμη web εφαρμογή πριν από την 3D υδρόγειο.

**Λειτουργικό slice:** manifest → 7d list → 30d lazy load → search country → country panel → filters → article source links.

**Αρχεία:** `web/src/`, `web/tests/`, `web/public/manifest.json`, `web/public/data/windows/`.

**Acceptance criteria:**
- Default 7d window φορτώνεται στην αρχή.
- Το 30d JSON φορτώνεται μόνο όταν επιλεγεί.
- Country search επιλέγει σωστά όλες τις διαθέσιμες χώρες, περιλαμβανομένων μικρών χωρών.
- Country panel δείχνει events, articles, dates, sources, category και approved score/status fields.
- Τα φίλτρα συνεργάζονται σωστά.
- Error/empty/loading states είναι σαφή.
- Η εφαρμογή λειτουργεί σε στενό mobile viewport με list-first layout.

**Verification:** Vitest για filtering/data transformations, `npm run build --prefix web`, manual desktop/mobile browser flow.

**Definition of Done:** η εφαρμογή είναι λειτουργική χωρίς globe και μπορεί να χρησιμοποιηθεί με λίστα/αναζήτηση/φίλτρα.

## Phase 7 — Globe Visualization

**Στόχος:** γεωγραφική απεικόνιση όλων των βασικών event types.

**Λειτουργικό slice:** country GeoJSON → Globe.gl polygons → country interactions → event highlighting/arcs → fallback.

**Αρχεία:** `web/src/globe/`, `web/src/components/`, `web/public/geo/countries.geojson`, geo mapping fixtures.

**Acceptance criteria:**
- Globe.gl loads pinned GeoJSON with Polygon/MultiPolygon geometries.
- Country click συγχρονίζεται με country panel.
- Hover tooltip αποδίδει country name και βασικό event count.
- Κατηγορίες έχουν σταθερή αντιστοίχιση με colors.
- Events 2–4 χωρών εμφανίζουν arcs από primary country.
- Events >4 χωρών δεν εμφανίζουν arcs.
- EU/INT/GLOBAL και unmapped codes δεν σπάνε rendering και ακολουθούν approved geo policy.
- Υπάρχει λειτουργική list-first/low-capability fallback όταν WebGL δεν είναι διαθέσιμο.
- Το public bundle χρησιμοποιεί pinned Natural Earth 5.1.1 / 110m και το D-09 mapping policy για XK/EU/INT/territories.

**Verification:** unit tests για GeoJSON/code mapping και arc rules, manual desktop interaction, WebGL-off/manual fallback και mobile inspection.

**Definition of Done:** όλα τα geo acceptance fixtures απεικονίζονται σωστά και η εφαρμογή παραμένει usable χωρίς WebGL.

## Phase 8 — Production Readiness and Daily Operation

**Στόχος:** ασφαλής και επαναλήψιμη δημοσίευση.

**Λειτουργικό slice:** GitHub Actions schedule/manual run → pipeline → validation gate → commit → Pages deployment → freshness status.

**Αρχεία:** `.github/workflows/daily_pipeline.yml`, `ci.yml`, `README.md`, `pipeline/utils/logging.py`, deployment config.

**Acceptance criteria:**
- `workflow_dispatch` εκτελεί το pipeline με test/limited mode.
- Daily schedule διατηρεί 24ωρη update cadence. Η exact UTC ώρα και cron expression είναι OPEN μέχρι Phase 8 και δεν επιλέγονται τώρα.
- GITHUB_TOKEN permissions είναι least privilege.
- Pages deployment γίνεται στο ίδιο run ή με εγκεκριμένο reliable mechanism.
- Logs δεν περιέχουν secrets.
- Last updated/data freshness στο frontend συμφωνεί με το τελευταίο successful run.
- Failure run δεν αντικαθιστά το τελευταίο καλό manifest/window.
- Το public repository και GitHub Pages είναι DECIDED D-11. Δεν εμφανίζονται secrets ή μη δημοσιεύσιμο περιεχόμενο στο repository ή στο public bundle.
- Η D-13 quota/cost ceiling επιβεβαιώνεται στον πραγματικό account και δεν ενεργοποιείται paid fallback. Η schedule δεν δημοσιεύει partial/invalid data σε quota failure.

**Verification:** full test/lint/build suite, GitHub `workflow_dispatch`, δοκιμή αποτυχίας, έλεγχος deployed pages και network tab για secrets.

**Definition of Done:** δύο ελεγχόμενα end-to-end runs, ένα επιτυχές και ένα σκόπιμα αποτυχημένο, επιβεβαιώνουν safe publication και rollback behavior· manual acceptance σε desktop/mobile.

## Release gate

Δεν ξεκινά επόμενη φάση αν:

1. η τρέχουσα φάση δεν έχει περάσει τα tests,
2. δεν έχει γίνει manual acceptance,
3. δεν έχει ενημερωθεί το `MEMORY.md`,
4. δεν έχει γίνει commit με σαφές μήνυμα,
5. παραμένει unresolved issue που επηρεάζει την επόμενη φάση.
