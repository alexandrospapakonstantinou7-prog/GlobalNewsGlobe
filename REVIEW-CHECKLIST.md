# Review Checklist — Global News Globe

Χρησιμοποίησε το checklist σε κάθε φάση. Κανένα phase δεν θεωρείται ολοκληρωμένο μόνο επειδή ο agent αναφέρει ότι τελείωσε.

## Scope and planning

- [ ] Η εργασία αντιστοιχεί στην τρέχουσα εγκεκριμένη φάση.
- [ ] Τα αρχεία που θα αλλάξουν συμφωνούν με το εγκεκριμένο plan.
- [ ] Δεν προστέθηκαν non-goals ή μη εγκεκριμένες dependencies.
- [ ] Όλες οι σχετικές αποφάσεις στο `docs/DECISIONS.md` είναι κλεισμένες.
- [ ] Οι DECIDED αποφάσεις δεν εμφανίζονται ως pending· οι PROVISIONAL/OPEN/BLOCKING δεν παρουσιάζονται ως final.
- [ ] Τελικό source whitelist/ownership δεν επινοήθηκε (D-02).
- [ ] D-04 source metadata schema ταιριάζει με το approved enum.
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

- [ ] Δεν υπάρχουν keys/tokens στο source code, fixtures, logs ή frontend bundle.
- [ ] GitHub Actions permissions είναι least privilege.
- [ ] Browser δεν καλεί LLM provider.
- [ ] Untrusted RSS/article text δεν αντιμετωπίζεται ως prompt instructions.

## Automated verification

- [ ] `python -m pytest -q`
- [ ] `ruff check .`
- [ ] `ruff format --check .`
- [ ] `npm test --prefix web`
- [ ] `npm run lint --prefix web`
- [ ] `npm run build --prefix web`
- [ ] Έχουν αναφερθεί πραγματικά exit codes και αποτυχίες.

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

- [ ] Όλα τα acceptance criteria της φάσης έχουν αποδειχθεί.
- [ ] Δεν υπάρχουν critical/high defects ανοικτά.
- [ ] `MEMORY.md` ενημερώθηκε.
- [ ] Commit message είναι συγκεκριμένο και καθαρό.
- [ ] Επόμενη φάση δεν ξεκινά χωρίς νέο plan/approval.
