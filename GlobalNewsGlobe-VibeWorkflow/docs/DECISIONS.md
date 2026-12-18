# Decision Register — Global News Globe

Οι παρακάτω αποφάσεις πρέπει να κλείσουν πριν από τις φάσεις που αναφέρονται. Ο agent δεν επιτρέπεται να τις υποθέσει.

| ID | Απόφαση | Τρέχουσα κατάσταση | Προτεινόμενη κατεύθυνση | Blocker για |
|---|---|---|---|---|
| D-01 | LLM provider/model ID | **BLOCKING** | Benchmark Flash-Lite υποψηφίου `gemini-3.5-flash-lite` έναντι εναλλακτικού, με 30–50 manually labelled items· επιλογή βάσει accuracy/fidelity/cost/quota | Phase 1 / 3 |
| D-02 | Τελικό source whitelist | **OPEN** | Επιλεγμένα διεθνή/περιφερειακά domains με region, RSS URL, ownership group και syndication group | Phase 2 |
| D-03 | GDELT max records και URL query limit | **OPEN** | Να μετρηθούν πειραματικά με live requests· να μείνουν configurable | Phase 2 |
| D-04 | Source classification schema | **BLOCKING** | Να οριστούν `INDEPENDENT`, `STATE_MEDIA`, `WIRE`, `UNKNOWN` και publisher/syndication groups | Phase 5 scoring |
| D-05 | Importance formula | **BLOCKING** | Βάρη/normalization για independent source groups, domain diversity, geographic diversity και temporal trend να καθοριστούν με fixtures | Phase 6 UI |
| D-06 | Reliability status precedence | **BLOCKING** | Να οριστεί ακριβές precedence/threshold για `CONFIRMED`, `SINGLE_SOURCE`, `STATE_MEDIA`, `LOW_COVERAGE` | Phase 6 UI |
| D-07 | Retention semantics | **BLOCKING** | Η αναφορά λέει «τουλάχιστον 30 ημέρες» και «μέγιστη διατήρηση 30 ημέρες αρχικά». Να διακριθεί retention των daily records από registry retention | Phase 5 |
| D-08 | GeoJSON source/version/scale | **OPEN** | Natural Earth pinned release (research εντόπισε 5.1.1· να επιλεγεί 110m/50m βάσει performance/visual quality) | Phase 7 |
| D-09 | Geopolitical boundary policy | **BLOCKING** | Επίσημη επιλογή mapping για disputed areas, `XK`, `EU`, `INT` και territories | Phase 7 |
| D-10 | Importance/reliability calculation location | **OPEN** | Πρόταση: Python pipeline/window generation αντί browser για ενιαίο αποτέλεσμα | Phase 5/6 |
| D-11 | Repository visibility | **BLOCKING** | Απόφαση public/private με βάση privacy των δεδομένων και διαθέσιμους GitHub Pages terms/free plan | Phase 8 |
| D-12 | Pages publish flow after GITHUB_TOKEN commit | **OPEN** | Πρόταση: daily workflow κάνει και deploy στο ίδιο run, επειδή GITHUB_TOKEN push δεν πυροδοτεί άλλο workflow | Phase 8 |
| D-13 | LLM quota/cost ceiling | **OPEN** | Επιβεβαίωση πραγματικών limits στο provider console και εφαρμογή token/batch budgets | Phase 0/8 |
| D-14 | Geographic fallback | **OPEN** | Επιβεβαίωση αν απαιτείται πραγματικός 2D map ή αρκεί λειτουργικό list-first fallback χωρίς WebGL | Phase 7 |

## Κανόνας αλλαγής

Κάθε απόφαση που αλλάζει πρέπει να καταγράφεται εδώ με ημερομηνία, rationale και επίπτωση σε PRD/Tech Design/Build Plan. Μην ενημερώνεις μόνο τον κώδικα.
