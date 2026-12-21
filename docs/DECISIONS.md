# Decision Register — Global News Globe

**Status:** Μερικώς κλειδωμένο. Οι εγγραφές με κατάσταση `DECIDED` αποτελούν approved baseline. Οι καταστάσεις `PROVISIONAL`, `OPEN`, `PARTLY DECIDED` και `BLOCKING` διατηρούνται μέχρι να ικανοποιηθούν οι σχετικές συνθήκες.
**Ημερομηνία:** 18 Δεκεμβρίου 2026

**Decision classes**
- `DECIDED`: approved baseline; synchronize PRD, Tech Design and Build Plan.
- `PROVISIONAL`: candidate rule; not final acceptance or production behavior.
- `OPEN`: unresolved choice requiring owner, configuration or account verification.
- `PARTLY DECIDED`: some boundary is fixed, but live verification remains required.
- `BLOCKING`: unresolved item required before the affected implementation phase.

## Προτεινόμενες αποφάσεις

| ID | Απόφαση | Κατάσταση | Προτεινόμενη επιλογή | Αιτιολόγηση / επόμενο βήμα |
|---|---|---|---|---|
| D-01 | LLM provider/model ID | **BLOCKING — benchmark required** | Provider: Google Gemini Developer API. Primary candidate: `gemini-3.5-flash-lite`. Benchmark against `gemini-3.8-flash` using the same 30–50 manually labelled examples. Keep provider and model ID configurable behind the existing adapter. | Το Flash-Lite είναι σχεδιασμένο για χαμηλού κόστους classification/extraction, αλλά δεν επιλέγεται οριστικά πριν μετρηθούν accuracy, country extraction, attribution, evidence fidelity, JSON validity, latency and quota. No automatic paid fallback. |
| D-02 | Τελικό source whitelist | **OPEN** | Ξεκίνημα με μικρό, επιμελημένο whitelist 12–15 publishers, με γεωγραφική κάλυψη από όλες τις βασικές περιοχές. Κάθε εγγραφή να περιέχει domain, enabled, region, rss_url, source_class, ownership_group και syndication_group. | Το ακριβές whitelist χρειάζεται ξεχωριστή επιλογή και έλεγχο RSS/ownership. Μην αφήσεις τον agent να επινοήσει domains, RSS endpoints ή ownership/syndication relationships. |
| D-03 | GDELT max records και URL query limit | **PARTLY DECIDED / LIVE TEST REQUIRED** | Αρχικό `maxrecords=75` ανά query. Διατήρησε δυνατότητα αύξησης έως το τεκμηριωμένο API maximum των 250. Το URL/query length limit να είναι configurable και να προκύψει από live tests με URL-encoded queries. | Η τεκμηρίωση GDELT αναφέρει default 75 και ανώτατο 250 για ArticleList. Δεν εντοπίζεται επίσημο σταθερό όριο μήκους query URL· άρα δεν ορίζουμε αυθαίρετο αριθμό πριν δοκιμές. Εφάρμοσε bounded retries και backoff σε 429/timeouts. |
| D-04 | Source classification schema | **DECIDED — schema v1** | Πεδίο/ENUM: `domain`, `enabled`, `source_class`, `region`, `rss_url`, `ownership_group`, `syndication_group`, `classification_note`, `reviewed_at`. Η `source_class` χρησιμοποιεί `INDEPENDENT`, `STATE_MEDIA`, `WIRE`, `UNKNOWN`. | Το `WIRE` είναι τύπος πηγής και όχι αυτόματη απόδειξη ανεξαρτησίας. Άρθρα που αναδημοσιεύουν το ίδιο wire story μετρούν ως μία πηγή. Το `UNKNOWN` δεν μετρά ως ανεξάρτητη διασταύρωση. Η ταξινόμηση δεν δηλώνει πολιτική ουδετερότητα. |
| D-05 | Importance formula | **PROVISIONAL — fixture validation required** | Πρώτη έκδοση: `importance = 100 × (0.50 × S + 0.20 × D + 0.20 × G + 0.10 × T)`, όπου όλα τα components κανονικοποιούνται στο `[0,1]`: `S` = distinct eligible publisher/ownership groups, `D` = distinct domains after syndication deduplication, `G` = distinct source regions, `T` = change in independent-source coverage over time. | Τα βάρη είναι αρχική, διαφανής υπόθεση και όχι επιστημονικά αποδεδειγμένη βαθμολογία. Κλείδωσέ τα μόνο αφού δημιουργηθούν fixtures για duplicate syndication, one-source stories, regional vs global coverage και increasing/decreasing coverage. Έκδοση αλγορίθμου π.χ. `importance_v1`. |
| D-06 | Reliability status precedence | **PROVISIONAL — fixture validation required** | Κανόνες με βάση distinct source groups, όχι article count: `CONFIRMED` όταν υπάρχουν τουλάχιστον 2 διαφορετικά επαληθευμένα non-state publisher groups· `STATE_MEDIA` όταν όλη η γνωστή κάλυψη προέρχεται αποκλειστικά από state-media groups και δεν υπάρχει eligible independent/wire group· `SINGLE_SOURCE` όταν υπάρχει ακριβώς ένα eligible publisher group ή δεν υπάρχουν δύο ανεξάρτητα groups· `LOW_COVERAGE` όταν δεν υπάρχει επαρκές provenance/source-group metadata ώστε να αξιολογηθεί η κάλυψη. | Το `CONFIRMED` σημαίνει cross-source coverage, όχι απόδειξη αλήθειας. Το `LOW_COVERAGE` πρέπει να αφορά έλλειψη επαρκών δεδομένων/προέλευσης, όχι απλώς μικρό πλήθος άρθρων. Έλεγξε όλες τις οριακές περιπτώσεις με fixtures πριν χρησιμοποιηθεί στο UI. |
| D-07 | Retention semantics | **DECIDED — v1** | Τα canonical `data/daily/*.json` διατηρούνται για τις τελευταίες 30 ημερολογιακές ημέρες UTC. Το `event_registry.json` διατηρεί compact event metadata/IDs πέρα από το 30ήμερο, χωρίς να κρατά ολόκληρα άρθρα. Τα 7d/30d windows και το manifest είναι παράγωγα και ξαναδημιουργούνται από τα daily files. | Έτσι ικανοποιείται το 30ήμερο ιστορικό χωρίς να χάνονται αμέσως τα stable event IDs. Τα παλαιότερα registry entries μπορούν να γίνουν `inactive`; η διαγραφή τους δεν γίνεται αυτόματα στο v1. |
| D-08 | GeoJSON source/version/scale | **DECIDED — v1** | Natural Earth `Admin 0 – Countries`, version `5.1.1`, scale `110m`. | Το 110m είναι ελαφρύτερο και κατάλληλο για παγκόσμια προβολή σε globe. Το 50m (ή λεπτομερέστερο) μένει εκτός MVP και εξετάζεται μόνο αν οι δοκιμές δείξουν ότι χρειάζεται. Pin the exact source file/version in the repository. |
| D-09 | Geopolitical boundary policy | **DECIDED — v1 policy** | Χρησιμοποίησε το default de-facto representation του pinned Natural Earth dataset. `XK` είναι ειδικό mapping alias για το Kosovo μόνο εφόσον υπάρχει αντίστοιχο feature στο επιλεγμένο dataset· διαφορετικά εμφανίζεται ως unmapped/special entity, χωρίς αυθαίρετο polygon. `EU` και `INT` είναι special entities χωρίς δικό τους polygon. Territories ακολουθούν τα features/codes του dataset. | Η πολιτική είναι χαρτογραφική συνέπεια για το v1, όχι δήλωση αναγνώρισης κρατικής υπόστασης. Μην αλλάζεις σύνορα χειροκίνητα ανά event. Κατέγραψε τις αντιστοιχίσεις σε ξεχωριστό mapping file και έλεγξέ τες με fixtures. |
| D-10 | Importance/reliability calculation location | **DECIDED** | Υπολογισμός στην Python κατά τη δημιουργία των rolling windows / public data bundle. Ο browser καταναλώνει έτοιμα scores και statuses. | Ίδια αποτελέσματα σε κάθε συσκευή, ευκολότερο testing, μικρότερο frontend complexity. Οι κανόνες παραμένουν versioned και deterministic. |
| D-11 | Repository visibility | **DECIDED — public repository / €0 hosting target** | Public repository και GitHub Pages. | Η public διάταξη υποστηρίζει τον €0 hosting στόχο. Το δημοσιευμένο site είναι δημόσια προσβάσιμο. Μη βάζεις secrets, προσωπικά δεδομένα ή μη δημοσιεύσιμο περιεχόμενο στο repository ή στο Pages bundle. |
| D-12 | Pages publish flow after GITHUB_TOKEN commit | **DECIDED** | Το ίδιο scheduled/manual workflow να κάνει collect → validate → update repository → build public bundle → deploy GitHub Pages. Μην εξαρτάσαι από δεύτερο workflow που ενεργοποιείται από push με `GITHUB_TOKEN`. | Ένα ενιαίο run έχει ελεγχόμενη σειρά ενεργειών και αποφεύγει το πρόβλημα μη-triggered downstream workflow. Το deploy γίνεται μόνο μετά από επιτυχή validation. |
| D-13 | LLM quota/cost ceiling | **OPEN — account verification required** | Αρχικό όριο πραγματικής χρέωσης: **$0 / €0**. Χρήση μόνο διαθέσιμου free tier μέχρι ρητή έγκριση του χρήστη για paid usage. Διαμόρφωσε max articles/run, max batches, max output tokens και bounded retries. Σε quota failure: σταμάτημα AI stage, διατήρηση raw inputs και μη δημοσίευση invalid/partial windows. | Τα quotas είναι project/model/account-specific και πρέπει να ελεγχθούν στο AI Studio Rate Limits/Usage πριν από το πρώτο live run. Καμία αυτόματη μετάβαση σε πληρωμένο μοντέλο. |
| D-14 | Geographic fallback | **DECIDED — MVP** | List-first fallback με country search/selection όταν WebGL δεν υποστηρίζεται ή αποτυγχάνει. Δεν υλοποιείται δεύτερος πλήρης 2D map engine στο MVP. | Κρατά λειτουργική την εφαρμογή σε αδύναμες συσκευές χωρίς να διπλασιάζει το γεωγραφικό rendering scope. Πραγματικός 2D χάρτης μπορεί να μπει σε μελλοντική έκδοση αν τεκμηριωθεί ανάγκη. |

## Additional unresolved implementation candidates

- **Pipeline failure threshold:** **PROVISIONAL**. Το 20% παραμένει αρχική candidate τιμή μόνο για αξιολόγηση με πραγματικά pipeline results. Δεν δημιουργείται production acceptance rule ή final decision ID μέχρι να υπάρξουν evidential fixtures/run results.
- **Cron/UTC schedule:** **OPEN**. Η baseline απαίτηση παραμένει ενημέρωση μία φορά ανά 24 ώρες. Η exact cron expression και η ώρα εκτέλεσης αποφασίζονται στο Phase 8 και πρέπει να παραμείνουν configurable.

## Owner-approved Phase 1 implementation constraints — 2026-12-21

- URL normalization lowercases the hostname, removes fragments and default HTTP/HTTPS ports, and removes `utm_*` parameters case-insensitively plus `gclid` and `fbclid`. Other query parameters and the original raw URL are preserved. `article_id` is SHA-256 of the normalized URL.
- Only verified publication timestamps are accepted. GDELT observation/seen timestamps are never substituted. Missing publication timestamps exclude the article from canonical daily articles and require an exclusion reason in run metadata. The GDELT publication timestamp field mapping remains unresolved.
- A browser-safe projection is generated from canonical daily JSON. It contains only the fields needed by the Phase 1 list and excludes raw descriptions and internal fields.
- Phase 1 enrichment uses only a deterministic mock. No provider, API key, or paid dependency is approved.
- The GDELT collector is parameterized for a single query with no assumed production query, publisher restriction, or request bound. Live execution remains blocked until the owner approves the exact query and bound.

These decisions do not close D-01, D-02, D-03, or D-13 and do not approve any GDELT timestamp mapping.

## Τι παραμένει blocker πριν από τις επόμενες φάσεις

1. **D-01:** ολοκλήρωση benchmark και επιλογή πραγματικού model ID.
2. **D-02:** έγκριση συγκεκριμένων domains, RSS endpoints και ownership/syndication groups.
3. **D-03:** live δοκιμές GDELT και επιβεβαίωση query splitting/backoff.
4. **D-05 και D-06:** tests με fixtures και έγκριση της πρώτης έκδοσης των scoring rules.
5. **D-13:** επιβεβαίωση quotas στο δικό σου AI Studio project.

## Πηγές επαλήθευσης

- Gemini 3.5 Flash-Lite model guide: https://docs.cloud.google.com/gemini/platform/models/gemini/3-5-flash-lite
- Gemini model lifecycle: https://docs.cloud.google.com/gemini/platform/models/model-versions
- GDELT DOC 2.0 API documentation: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
- Natural Earth 110m Cultural Vectors: https://www.naturalearthdata.com/downloads/110m-cultural-vectors/
- Natural Earth 50m Cultural Vectors: https://www.naturalearthdata.com/downloads/50m-cultural-vectors/
- GitHub Pages availability: https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages
- GitHub Pages repository/publication requirements: https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site

## Κανόνας αλλαγής

Κάθε εγκεκριμένη αλλαγή πρέπει να καταγράφεται εδώ με ημερομηνία, rationale και επίπτωση σε PRD/Tech Design/Build Plan. Μην ενημερώνεις μόνο τον κώδικα. Οι καταστάσεις `PROVISIONAL` γίνονται `DECIDED` μόνο μετά την επιτυχή ολοκλήρωση των αναφερόμενων tests.
