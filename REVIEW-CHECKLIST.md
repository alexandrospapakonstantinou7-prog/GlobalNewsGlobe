# Review Checklist — Global News Globe

Χρησιμοποίησε το checklist σε κάθε φάση. Κανένα phase δεν θεωρείται ολοκληρωμένο μόνο επειδή ο agent αναφέρει ότι τελείωσε.

## Scope and planning

- [x] Η εργασία αντιστοιχεί στην τρέχουσα εγκεκριμένη φάση.
- [x] Τα αρχεία που αλλάχτηκαν συμφωνούν με το εγκεκριμένο Phase 1 plan. Προστέθηκε μόνο το `web/package.json` `dev` script επειδή το προβλεπόμενο preview command δεν υπήρχε· δεν προστέθηκε dependency.
- [x] Δεν προστέθηκαν non-goals ή μη εγκεκριμένες dependencies.
- [ ] Όλες οι σχετικές αποφάσεις στο `docs/DECISIONS.md` είναι κλεισμένες. (Το live query/request bound και η GDELT publication timestamp mapping παραμένουν unresolved.)
- [x] Οι DECIDED αποφάσεις δεν εμφανίζονται ως pending· οι PROVISIONAL/OPEN/BLOCKING δεν παρουσιάζονται ως final.
- [x] Δεν επινοήθηκαν source publishers/ownership, query settings, request limits ή GDELT publication timestamp mappings.
- [x] Οι Phase 1 URL normalization και exclusion decisions καταγράφηκαν στα project docs.
- [x] D-04 source metadata schema ταιριάζει με το approved enum.
- [ ] D-07 retention κρατά 30 UTC days και compact registry metadata.
- [ ] D-08/D-09 Natural Earth 5.1.1 / 110m και XK/EU/INT mapping έχουν περάσει τα fixtures.
- [ ] D-11 public repository και D-12 same-workflow deployment είναι συμβατά με το phase scope.
- [ ] D-13 δεν επιτρέπει paid fallback ή partial window publishing σε quota failure.
- [ ] Το 20% pipeline-failure threshold παραμένει PROVISIONAL και δεν γίνεται production rule.
- [ ] Η exact cron/UTC schedule παραμένει OPEN μέχρι Phase 8.

## Data integrity

- [x] Raw article title/URL/domain/date παραμένουν αμετάβλητα από το mock enrichment (fixture tests).
- [x] Normalized URL και article ID είναι deterministic με τους approved κανόνες.
- [ ] RSS entries δεν δημιουργούν duplicate articles.
- [x] Mock enrichment output έχει schema validation.
- [x] Evidence αντιστοιχεί ακριβώς στο διαθέσιμο input.
- [x] Failed/invalid mock enrichment δεν διαγράφει raw article.
- [x] Missing/invalid verified publication timestamp αποκλείεται από τα canonical articles και καταγράφεται με reason· το GDELT `seendate` δεν χρησιμοποιείται.
- [ ] Event IDs προέρχονται από Python/registry logic.
- [ ] Ambiguous event matching δεν προκαλεί αυτόματη συγχώνευση.

## Storage and publication

- [x] Fixture daily JSON είναι canonical και schema-valid, με counter/referential-integrity checks.
- [x] Browser projection περιέχει μόνο title/domain/date/gist/category/source URL και αποκλείει raw descriptions/internal IDs.
- [ ] Registry/window/manifest ενημερώνονται συνεκτικά.
- [ ] Τα windows αναδημιουργούνται από daily files.
- [ ] Αποτυχημένο run δεν δημοσιεύει νέο manifest.
- [ ] Δεν δημιουργούνται duplicate records σε rerun.

## Security

- [x] Δεν υπάρχουν keys/tokens στο source code, fixtures, logs ή frontend bundle. (Automated repository text scan found no matches.)
- [x] GitHub Actions permissions είναι least privilege. (CI declares `contents: read`.)
- [x] Browser δεν καλεί LLM provider.
- [ ] Untrusted RSS/article text δεν αντιμετωπίζεται ως prompt instructions.

## Automated verification

- [x] `python -m pip install -e ".[dev]"` — PASS: Python 3.12.10, including discovered `pipeline.*` packages.
- [x] Fixture CLI — PASS: 1 canonical article, 1 excluded article, 1 valid enrichment; no network request.
- [x] `python -m pytest -q` — PASS: 30 tests passed.
- [x] `ruff check .` — PASS.
- [x] `ruff format --check .` — PASS: 28 files formatted.
- [x] `npm ci --prefix web` — PASS with npm 10.9.9/Node 22.23.4; 0 vulnerabilities (npm reported an eslint support deprecation warning).
- [x] `npm test --prefix web` — PASS: 4 tests passed.
- [x] `npm run lint --prefix web` — PASS.
- [x] `npm run build --prefix web` — PASS.
- [x] `git diff --check` — PASS after removing Markdown trailing whitespace.
- [x] Έχουν αναφερθεί πραγματικά exit codes και αποτυχίες.

## Manual verification

- [x] Το fixture preview ανοίγει local και εμφανίζει το αναμενόμενο άρθρο· deployed validation δεν είναι Phase 1 scope.
- [ ] 7-day window λειτουργεί.
- [ ] 30-day window φορτώνεται lazy.
- [ ] Country search/country panel λειτουργούν.
- [x] Το source link εμφανίζεται με το original raw URL και `rel="noopener noreferrer"` (το external destination δεν ανοίχθηκε).
- [ ] Globe click/highlight/arcs λειτουργούν (όταν η φάση περιλαμβάνει Globe).
- [ ] Mobile list-first layout είναι usable.
- [ ] Data freshness αντιστοιχεί στο τελευταίο επιτυχημένο run.

## Release/phase closure

- [ ] Όλα τα acceptance criteria της φάσης έχουν αποδειχθεί. Live GDELT run/timestamp mapping παραμένουν blocked· δεν εκτελέστηκε live request.
- [x] Δεν υπάρχουν critical/high defects ανοικτά στο fixture-based Phase 1 scope.
- [x] `MEMORY.md` ενημερώθηκε.
- [ ] Commit message είναι συγκεκριμένο και καθαρό.
- [x] Επόμενη φάση δεν ξεκινά χωρίς νέο plan/approval.
