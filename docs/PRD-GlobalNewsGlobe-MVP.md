# PRD — Global News Globe MVP

**Έκδοση:** 1.0-draft  
**Ημερομηνία:** 18 Δεκεμβρίου 2026  
**Κατάσταση:** Για review και κλείδωμα αποφάσεων πριν από implementation  
**Προϊόν:** Global News Globe

## 1. Product statement

Το Global News Globe είναι μια προσωπική εφαρμογή παρακολούθησης παγκόσμιων ειδήσεων. Συλλέγει άρθρα από επιλεγμένες διεθνείς πηγές, τα ταξινομεί γεωγραφικά και θεματικά με AI, συνδέει άρθρα που αναφέρονται στο ίδιο πραγματικό γεγονός και παρουσιάζει τα events σε στατική web εφαρμογή με διαδραστική 3D υδρόγειο.

Η βασική οντότητα είναι το **event**. Τα άρθρα αποτελούν τις επιμέρους αναφορές/πηγές ενός event.

## 2. Πρόβλημα και στόχος

Ο χρήστης χρειάζεται να καταλαβαίνει τι συμβαίνει ανά χώρα και ποια γεγονότα επηρεάζουν περισσότερες χώρες, χωρίς να επισκέπτεται πολλά ειδησεογραφικά sites. Το προϊόν πρέπει να βοηθά στην εξερεύνηση της γεωγραφικής έκτασης και της κάλυψης ενός γεγονότος, χωρίς να ισχυρίζεται ότι πιστοποιεί την αλήθεια του.

### Μετρήσιμο αποτέλεσμα v1

- Αυτόματη ημερήσια ενημέρωση.
- Προβολή δεδομένων 7 και 30 ημερών.
- Διατήρηση τουλάχιστον 30 ημερών ιστορικού.
- Άρθρα μόνο από ενεργές/εγκεκριμένες πηγές.
- Deduplication και σταθερά article IDs.
- Δομημένο enrichment με ελεγχόμενες κατηγορίες και γεωγραφικά πεδία.
- Συνεπές event identity μεταξύ διαδοχικών ημερών.
- Web εφαρμογή με λίστα, country panel, φίλτρα και 3D globe.

## 3. Κοινό και βασικά σενάρια χρήσης

**Κύριος χρήστης:** ένας προσωπικός χρήστης. Δεν υπάρχει multi-user workflow.

Βασικά σενάρια:

1. Ανοίγει την εφαρμογή και βλέπει τα σημαντικότερα events των τελευταίων 7 ημερών.
2. Αλλάζει σε παράθυρο 30 ημερών.
3. Επιλέγει χώρα από την υδρόγειο ή από αναζήτηση και βλέπει τα σχετικά events.
4. Εξετάζει ένα πολυεθνικό event και βλέπει τις εμπλεκόμενες χώρες.
5. Ανοίγει τα άρθρα των πηγών για να εξετάσει τις αρχικές αναφορές.
6. Φιλτράρει ανά κατηγορία, χρονικό παράθυρο, χώρα, importance και reliability status.
7. Ελέγχει πότε ενημερώθηκαν τα δεδομένα και διαβάζει τη μεθοδολογία/περιορισμούς.

## 4. MVP scope

### 4.1 Must-have

**Data ingestion**
- GDELT DOC 2.0 ως κύρια πηγή άρθρων.
- Whitelist domains σε `config/sources.json`.
- Αγγλόφωνη συλλογή, όπως ορίζει η v1 αναφορά.
- Configurable geographical query groups.
- Dynamic query splitting με βάση το πραγματικό URL encoding και configurable length limit.
- Συμπληρωματικά RSS descriptions, matched σε ήδη υπάρχοντα GDELT articles μέσω normalized URL.
- Canonical URL normalization και deterministic `article_id`.
- Deduplication και UTC timestamps.

**AI enrichment**
- Κλειστό σύνολο category labels.
- `gist` έως 25 λέξεις.
- `primary_country`, `involved_countries`, `geo_scope`.
- `attribution`, `evidence`, `summary_basis`, `context_level`.
- Structured JSON output όπου υποστηρίζεται.
- Batch processing με αρχικό `BATCH_SIZE = 30`.
- Independent validation κάθε εγγραφής και retry μόνο των αποτυχημένων batches.
- Ground-truth set 30–50 άρθρων.

**Event intelligence**
- Persistent `event_registry.json`.
- Candidate retrieval με χώρα, keywords, ομοιότητα, ημερομηνία και category.
- LLM decision: match / new event / insufficient evidence.
- Event IDs παράγονται και ελέγχονται από Python, όχι αυθαίρετα από LLM.
- Διακριτά concepts `event` και `topic`.

**Storage and operations**
- Daily JSON files με run metadata, raw articles και enrichments.
- Event registry.
- Rolling windows 7/30 ημερών.
- Manifest.
- Atomic/validated publication: κανένα νέο manifest όταν το run είναι προβληματικό.
- Daily scheduled workflow και manual workflow dispatch.
- Logs, counts, failure metrics και last-updated status.

**Web application**
- Static HTML/CSS/JavaScript application.
- 7-day default and 30-day selection.
- News/event list.
- Country search and country panel.
- Filters: category, time window, country, importance, reliability status.
- Globe.gl 3D globe, clickable countries, category styling, country highlights.
- Multi-country event arcs για 2–4 χώρες· πάνω από 4 χώρες παρουσιάζονται ως global event χωρίς arcs.
- Desktop globe-first και mobile list-first design.
- How it works / methodology page.
- Direct links προς τα πρωτογενή δημοσιεύματα.

### 4.2 Walking Skeleton

Πριν από πλήρη συλλογή και globe, παραδίδεται η ελάχιστη end-to-end αλυσίδα:

`ένα GDELT query → μικρός αριθμός άρθρων → ένα LLM batch → validation → ένα daily JSON → απλή HTML list`

Η Walking Skeleton δεν θεωρείται ολοκληρωμένο MVP. Αποδεικνύει ότι το data path λειτουργεί και μειώνει το ρίσκο πριν επεκταθεί η πολυπλοκότητα.

## 5. Εκτός MVP (Non-goals)

- User accounts, login, authentication ή user profiles.
- Multi-user access controls.
- Backend server για page requests.
- Εξωτερική managed database.
- Συνδρομές, πληρωμές ή paid news feeds.
- Πλήρης ανάκτηση/αποθήκευση άρθρων από εκδότες.
- Ειδοποιήσεις.
- Personal watchlists και custom filters που αποθηκεύονται ανά χρήστη.
- Topic-following UI και long-range historical tracking πέρα από το όριο v1.
- Timeline για κάθε event.
- Advanced contradiction analysis ή source-bias analysis.
- Αυτόματη επιβεβαίωση αλήθειας.
- Πάνω από 30 ημέρες ιστορικού ως απαίτηση v1.
- Πρόσθετα news sources εκτός από GDELT και το επιλεγμένο RSS whitelist.

## 6. Λειτουργικές απαιτήσεις και acceptance criteria

### FR-01 — Source whitelist

Κάθε ενεργή πηγή στο `config/sources.json` πρέπει να έχει `domain`, `enabled`, `source_class`, `region`, `rss_url`, `ownership_group`, `syndication_group`, `classification_note` και `reviewed_at`. Επιτρεπτές τιμές `source_class`: `INDEPENDENT`, `STATE_MEDIA`, `WIRE`, `UNKNOWN`. Άρθρα από domain εκτός του final approved whitelist απορρίπτονται από το canonical dataset.

Το final whitelist, τα RSS endpoints και οι ownership/syndication relationships παραμένουν OPEN υπό D-02. Δεν επιτρέπεται η επινόησή τους από τον agent.

**Acceptance:** fixture με ενεργό, απενεργοποιημένο και άγνωστο domain παράγει ακριβώς τις αναμενόμενες εγγραφές. Η αλλαγή του JSON config αλλάζει τη συλλογή χωρίς τροποποίηση κώδικα.

### FR-02 — GDELT collection

Ο collector δημιουργεί queries από τις ενεργές πηγές και τα γεωγραφικά groups. Επιλέγει sort mode μέσω config. Τα μεγάλα queries χωρίζονται δυναμικά με έλεγχο του URL μετά το encoding.

**Acceptance:** κανένα generated URL δεν υπερβαίνει το ρυθμισμένο όριο· όλα τα query chunks εκτελούνται ή καταγράφουν με σαφήνεια την αποτυχία τους· η συγχώνευση αποτελεσμάτων δεν χάνει source metadata.

Για το Phase 1 υλοποιείται parameterized single-query collector χωρίς production defaults για query settings, publisher restrictions ή request limits. Live GDELT execution παραμένει blocked μέχρι να εγκριθούν ρητά το query και το request bound.

### FR-03 — RSS enrichment

RSS entries δεν δημιουργούν νέα άρθρα. Μόνο προσθέτουν περιγραφή σε GDELT article με matching normalized URL.

**Acceptance:** RSS entry με matching URL προσθέτει description· unmatched RSS entry αγνοείται ως standalone article· αποτυχημένο feed δεν διακόπτει τις υπόλοιπες πηγές.

### FR-04 — Normalization and deduplication

Το αρχικό URL διατηρείται αμετάβλητο. Το normalized URL κάνει lowercase μόνο στο hostname, αφαιρεί fragments και default HTTP/HTTPS ports, και αφαιρεί `utm_*` parameters case-insensitively, `gclid` και `fbclid`. Όλα τα υπόλοιπα query parameters διατηρούνται. Δεν εφαρμόζονται επιθετικοί μετασχηματισμοί. Το `article_id` είναι deterministic SHA-256 hash του normalized URL.

**Acceptance:** ίδιο URL από δύο queries παράγει ένα article ID· επανεκτέλεση του ίδιου fixture δεν δημιουργεί νέα εγγραφή· διαφορετικό canonical URL δεν συγχωνεύεται χωρίς κανόνα.

Publication timestamps αποθηκεύονται σε UTC μόνο όταν είναι verified, timezone-aware publication timestamps. GDELT observation/seen timestamps δεν χρησιμοποιούνται ως publication timestamps. Όταν το publication timestamp λείπει ή δεν είναι έγκυρο/verified, το άρθρο εξαιρείται από το canonical daily `articles` και το run καταγράφει το article ID μαζί με τον λόγο εξαίρεσης.

### FR-05 — AI enrichment

Το LLM χρησιμοποιεί μόνο τα παρεχόμενα δεδομένα. Δεν παράγει/μεταβάλλει title, URL, domain ή publication timestamp. Το `evidence` πρέπει να υπάρχει αυτούσιο στο διαθέσιμο title/description. Άγνωστη πληροφορία αποδίδεται ως `null`.

**Acceptance:** κάθε input article έχει είτε ένα validated enrichment είτε καταγεγραμμένο rejection· category, geo_scope, attribution, summary_basis και context_level ανήκουν στα επιτρεπόμενα enums· `gist` ≤25 λέξεις· evidence substring check περνά.

### FR-06 — AI quality

Το ground-truth set περιλαμβάνει 30–50 άρθρα με χειροκίνητα επιβεβαιωμένα labels.

**Acceptance:** ≥90% accuracy στο primary country και ≥85% accuracy στο category στο σταθερό test set. Event matching και attribution αναφέρονται ξεχωριστά και δεν συγχωνεύονται σε μία συνολική μετρική.

### FR-07 — Event identity

Το pipeline συγκρίνει κάθε νέο άρθρο με περιορισμένο candidate set. Το LLM επιστρέφει απόφαση match/new/uncertain. Τα event IDs δημιουργούνται από Python και καταγράφονται στο registry.

**Acceptance:** επανεκτέλεση του ίδιου dataset διατηρεί τα ίδια IDs· ένα άρθρο χωρίς ασφαλή αντιστοίχιση δεν συγχωνεύεται· ένα topic δεν συγχωνεύει διαφορετικά events.

### FR-08 — Validation and failure handling

File, article και run-level validation είναι ανεξάρτητα. Μια invalid enrichment εγγραφή δεν απορρίπτει τα raw article δεδομένα. Αποτυχημένο/προβληματικό run δεν δημοσιεύει νέα κανονική έκδοση.

**Acceptance:** tests καλύπτουν malformed JSON, unknown enum, duplicate IDs, invalid country code, missing article, invalid evidence, LLM timeout, GDELT timeout και αποτυχημένο commit.

### FR-09 — Storage and windows

Τα daily files είναι canonical. Τα rolling windows και το manifest είναι derived outputs. Το manifest ενημερώνεται μόνο μετά από επιτυχημένο validation όλων των παραγόμενων αρχείων.

Τα canonical `data/daily/*.json` διατηρούνται για τις τελευταίες 30 ημερολογιακές ημέρες UTC. Το `event_registry.json` διατηρεί compact event metadata/IDs πέρα από το 30ήμερο χωρίς να κρατά ολόκληρα άρθρα. Τα παλαιότερα registry entries μπορούν να γίνουν `inactive`, αλλά δεν διαγράφονται αυτόματα στο MVP v1.

**Acceptance:** από 30 daily fixtures δημιουργούνται σωστά τα 7d και 30d datasets· το 7d window περιέχει μόνο τις τελευταίες 7 ημέρες· το 30d περιέχει μόνο τις τελευταίες 30 ημερολογιακές ημέρες UTC· τα daily αρχεία πέρα από τις τελευταίες 30 αφαιρούνται από canonical data χωρίς να διαγράφεται το compact event registry· το manifest δείχνει τα σωστά paths και timestamps.

### FR-10 — Frontend data loading

Η εφαρμογή διαβάζει το manifest, φορτώνει αρχικά 7 ημέρες και φορτώνει το 30d window μόνο όταν το επιλέξει ο χρήστης. Τα ήδη φορτωμένα δεδομένα επαναχρησιμοποιούνται.

**Acceptance:** η αρχική φόρτωση δεν ζητά το 30d αρχείο· εναλλαγή σε 30d φορτώνει μία φορά το σχετικό JSON· invalid/missing manifest εμφανίζει ελεγχόμενο error state.

### FR-11 — Country exploration

Click σε χώρα ή επιλογή της από search εμφανίζει τα σχετικά events. Το country panel εμφανίζει τίτλο event, category, source article links, dates, reliability status και importance score.

**Acceptance:** country search λειτουργεί και για μικρές χώρες· click στη χώρα και επιλογή της από search καταλήγουν στην ίδια κατάσταση φίλτρων/selection.

### FR-12 — Globe and cross-country events

Η 3D globe απεικονίζει country polygons, category styling, highlights και arcs σύμφωνα με τον κανόνα 2–4 χωρών.

Η εφαρμογή χρησιμοποιεί pinned Natural Earth `Admin 0 – Countries`, έκδοση `5.1.1`, scale `110m`. Το `XK` χρησιμοποιείται ως Kosovo alias μόνο αν υπάρχει αντίστοιχο feature στο pinned dataset. Οι `EU` και `INT` είναι special entities χωρίς polygon. Η πολιτική απεικόνισης ακολουθεί το default de-facto representation του pinned dataset χωρίς χειροκίνητη αλλαγή συνόρων ανά event.

Όταν WebGL δεν υποστηρίζεται ή αποτυγχάνει, η εφαρμογή χρησιμοποιεί λειτουργικό list-first fallback με country search/selection. Δεν υλοποιείται δεύτερος πλήρης 2D map engine στο MVP.

**Acceptance:** ένα event με 1 χώρα τονίζει μόνο τη χώρα· event με 2–4 χώρες τονίζει όλες και δημιουργεί arcs από primary country· event με >4 χώρες δεν δημιουργεί arcs· GLOBAL και ειδικές οντότητες δεν εμφανίζονται ως ανύπαρκτα country polygons.

### FR-13 — Transparency

Η εφαρμογή εμφανίζει last updated/data freshness και εξηγεί πηγές, AI limits, importance/reliability semantics και γνωστούς περιορισμούς.

**Acceptance:** η σελίδα How it works περιέχει τις εγκεκριμένες περιγραφές των status και δεν παρουσιάζει `CONFIRMED` ως εγγύηση αλήθειας.

Η προτεινόμενη importance formula και τα reliability precedence rules στο D-05/D-06 παραμένουν PROVISIONAL μέχρι fixture validation και ρητή έγκριση. Δεν παρουσιάζονται ως επιστημονικά αποδεδειγμένα thresholds.

### FR-14 — Security

Τα LLM API keys αποθηκεύονται αποκλειστικά στα GitHub Actions Secrets. Το GitHub token παραχωρεί μόνο τα αναγκαία workflow permissions. Ο browser δεν λαμβάνει secrets.

**Acceptance:** repository scan δεν βρίσκει credentials· frontend bundle και network requests δεν περιέχουν API keys· logs δεν εμφανίζουν secrets.

## 7. Data vocabulary

### News categories

`POLITICS`, `GEOPOLITICS_DEFENSE`, `ECONOMY_MARKETS`, `ENERGY`, `TECHNOLOGY`, `CLIMATE_ENVIRONMENT`, `SOCIETY`, `OTHER`.

Το `OTHER` δεν προβάλλεται στην κύρια λίστα v1.

### Geographic scope

`LOCAL`, `BILATERAL`, `REGIONAL`, `GLOBAL`.

### Attribution

`FACT`, `CLAIM`, `OPINION`.

### Summary basis

`TITLE_ONLY`, `RSS_DESCRIPTION`, `ARTICLE_CONTENT`. Το `ARTICLE_CONTENT` παραμένει reserved όσο η πλήρης ανάκτηση άρθρων είναι εκτός scope.

### Context level

`LOW`, `MEDIUM`, `HIGH`, με βάση το πραγματικά διαθέσιμο περιεχόμενο.

### Reliability states

`CONFIRMED`, `SINGLE_SOURCE`, `STATE_MEDIA`, `LOW_COVERAGE`. Οι ακριβείς κανόνες και το precedence πρέπει να κλειδώσουν στο `docs/DECISIONS.md` πριν υλοποιηθεί το scoring.

## 8. Constraints

- Στόχος κόστους: 0€ για υποδομή/hosting, όχι εγγύηση μηδενικού κόστους LLM.
- Χρήση GDELT και RSS σύμφωνα με τα επιτρεπόμενα terms/limits.
- Αγγλόφωνο dataset, AI output και UI.
- Python pipeline και static website.
- Ιστορικά daily data ως canonical source.
- Καμία μυστική πληροφορία στο frontend.
- Επαναληψιμότητα και idempotency.
- Απόρριψη μη έγκυρου AI enrichment χωρίς απώλεια raw article.
- Μηδενική πραγματική χρέωση LLM σύμφωνα με D-13 μέχρι explicit owner approval για paid usage. Σε quota failure σταματά το AI stage, διατηρούνται τα raw inputs και δεν δημοσιεύεται partial/invalid window.

## 9. Definition of MVP complete

Το MVP ολοκληρώνεται όταν περάσουν όλα τα FR acceptance criteria, τα automated tests, η χειροκίνητη δοκιμή σε desktop/mobile, το scheduled pipeline και η επαλήθευση 7d/30d ιστορικού. Η υδρόγειος δεν είναι προϋπόθεση για το πρώτο Walking Skeleton, αλλά είναι απαίτηση του τελικού MVP.

## 10. Αποφάσεις που εμποδίζουν το implementation

Αναλυτικά στο `docs/DECISIONS.md`. Τα βασικά blockers είναι:

- Τελικός LLM provider/model μετά από benchmark.
- Τελικό source whitelist και ownership/syndication relationships.
- GDELT live limits/query behavior.
- Προσωρινή importance formula και reliability precedence μετά από fixture validation.
- Επιβεβαίωση LLM quotas/cost ceiling.

Οι D-04, D-07, D-08, D-09, D-10, D-11, D-12 και D-14 είναι locked baseline και δεν είναι blockers.

## Handoff Context

- **Project:** Global News Globe.
- **Current state:** documentation baseline; no code implementation yet.
- **Product unit:** event; articles are evidence/source records.
- **Default data window:** 7 days; alternative 30 days.
- **Primary collection:** GDELT DOC 2.0; RSS is supplementary and URL-matched.
- **Backend:** Python pipeline executed by GitHub Actions.
- **LLM:** provider-neutral adapter; Flash-Lite candidate; exact model pending benchmark.
- **Persistence:** daily JSON + persistent event registry + derived windows/manifest in Git.
- **Frontend:** static HTML/CSS/JS with Globe.gl on GitHub Pages.
- **Next step:** resolve blocking decisions, then ask coding agent to plan Phase 0 only. No code before plan approval.

```json
{
  "project": "Global News Globe",
  "slug": "global-news-globe",
  "document": "PRD",
  "version": "1.0-draft",
  "status": "review_required",
  "mvp_default_window_days": 7,
  "mvp_max_window_days": 30,
  "primary_source": "GDELT DOC 2.0",
  "supplementary_sources": ["RSS"],
  "pipeline": "Python + GitHub Actions",
  "llm_provider": "pending_benchmark",
  "frontend": "Vanilla JavaScript + Globe.gl",
  "hosting": "GitHub Pages",
  "implementation_started": false,
  "blocking_decisions": [
    "llm_provider_and_model",
    "final_source_whitelist",
    "gdelt_live_query_limits",
    "importance_formula",
    "reliability_precedence",
    "llm_quota_and_cost"
  ]
}
```
