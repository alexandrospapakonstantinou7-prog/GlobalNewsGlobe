# Review Checklist — Global News Globe

Χρησιμοποίησε το checklist σε κάθε φάση. Κανένα phase δεν θεωρείται ολοκληρωμένο μόνο επειδή ο agent αναφέρει ότι τελείωσε.

## Scope and planning

- [x] Η εργασία αντιστοιχεί στην τρέχουσα εγκεκριμένη φάση.
- [x] Τα αρχεία που αλλάχτηκαν συμφωνούν με το εγκεκριμένο Phase 0 plan.
- [x] Δεν προστέθηκαν non-goals ή μη εγκεκριμένες dependencies.
- [ ] Όλες οι σχετικές αποφάσεις στο `docs/DECISIONS.md` είναι κλεισμένες. (Δεν απαιτούνται όλες για Phase 0· D-01/D-02/D-03/D-05/D-06/D-13 παραμένουν OPEN/BLOCKING/PROVISIONAL.)
- [x] Οι DECIDED αποφάσεις δεν εμφανίζονται ως pending· οι PROVISIONAL/OPEN/BLOCKING δεν παρουσιάζονται ως final.
- [x] Τελικό source whitelist/ownership δεν επινοήθηκε (D-02).
- [x] D-04 source metadata schema ταιριάζει με το approved enum.
- [ ] D-07 retention κρατά 30 UTC days και compact registry metadata.
- [ ] D-08/D-09 Natural Earth 5.1.1 / 110m και XK/EU/INT mapping έχουν περάσει τα fixtures.
- [ ] D-11 public repository και D-12 same-workflow deployment είναι συμβατά με το phase scope.
- [ ] D-13 δεν επιτρέπει paid fallback ή partial window publishing σε quota failure.
- [ ] Το 20% pipeline-failure threshold παραμένει PROVISIONAL και δεν γίνεται production rule.
- [ ] Η exact cron/UTC schedule παραμένει OPEN μέχρι Phase 8.

## Data integrity

- [ ] Raw article title/URL/domain/date παραμένουν αμετάβλητα.
- [ ] Normalized URL και article ID είναι deterministic.
- [ ] RSS entries δεν δημιουργούν duplicate articles.
- [ ] LLM output έχει schema validation.
- [ ] Evidence αντιστοιχεί ακριβώς στο διαθέσιμο input.
- [ ] Failed enrichment δεν διαγράφει raw article.
- [ ] Event IDs προέρχονται από Python/registry logic.
- [ ] Ambiguous event matching δεν προκαλεί αυτόματη συγχώνευση.

## Storage and publication

- [ ] Daily JSON είναι canonical και schema-valid.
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

- [x] `python -m pytest -q` — PASS: 14 tests passed.
- [x] `ruff check .` — PASS.
- [x] `ruff format --check .` — PASS: 15 files formatted.
- [x] `npm ci --prefix web` — PASS with npm 10.9.9/Node 22.24.0.
- [x] `npm test --prefix web` — PASS: 2 tests passed.
- [x] `npm run lint --prefix web` — PASS.
- [x] `npm run build --prefix web` — PASS.
- [x] Έχουν αναφερθεί πραγματικά exit codes και αποτυχίες.

## Manual verification

- [ ] Το app ανοίγει local και deployed.
- [ ] 7-day window λειτουργεί.
- [ ] 30-day window φορτώνεται lazy.
- [ ] Country search/country panel λειτουργούν.
- [ ] Source links ανοίγουν σωστά.
- [ ] Globe click/highlight/arcs λειτουργούν (όταν η φάση περιλαμβάνει Globe).
- [ ] Mobile list-first layout είναι usable.
- [ ] Data freshness αντιστοιχεί στο τελευταίο επιτυχημένο run.

## Release/phase closure

- [ ] Όλα τα acceptance criteria της φάσης έχουν αποδειχθεί. (CI execution and clean-clone verification remain to be confirmed.)
- [x] Δεν υπάρχουν critical/high defects ανοικτά στο Phase 0 scope.
- [x] `MEMORY.md` ενημερώθηκε.
- [ ] Commit message είναι συγκεκριμένο και καθαρό.
- [x] Επόμενη φάση δεν ξεκινά χωρίς νέο plan/approval.
