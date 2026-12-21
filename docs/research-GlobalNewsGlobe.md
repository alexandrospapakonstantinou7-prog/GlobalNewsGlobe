# Global News Globe — Research Findings

**Ημερομηνία σύνταξης:** 18 Δεκεμβρίου 2026  
**Βάση:** Τεχνική αναφορά Global News Globe v2.0 (18/12/2026) και έλεγχος πρωτογενών τεχνικών πηγών.  
**Κατάσταση:** Αρχική τεχνική έρευνα. Δεν αποτελεί πλήρη αξιολόγηση αγοράς ή ανεξάρτητο fact-check της κάλυψης του GDELT.

## 1. Executive summary

Το Global News Globe είναι προσωπική εφαρμογή παρακολούθησης διεθνών γεγονότων. Η κεντρική μονάδα πληροφορίας είναι το **event**, όχι το μεμονωμένο άρθρο. Η εφαρμογή συγκεντρώνει άρθρα από επιλεγμένα μέσα, τα εμπλουτίζει με AI, αντιστοιχίζει άρθρα σε διαχρονικά events και τα παρουσιάζει σε στατική web εφαρμογή με 3D globe.

Η αρχιτεκτονική που προκύπτει από την αναφορά παραμένει κατάλληλη για αρχικό MVP:

`GitHub Actions → Python pipeline → GDELT + RSS → LLM enrichment → Event Registry → JSON storage → GitHub Pages → Globe.gl`

Δεν απαιτείται server-side backend για να εξυπηρετεί επισκέπτες. Τα API credentials χρησιμοποιούνται μόνο στο pipeline και δεν αποστέλλονται ποτέ στον browser.

## 2. Τι έχει ήδη αποφασιστεί στην αρχική αναφορά

| Πεδίο | Υφιστάμενη απόφαση |
|---|---|
| Product unit | Event, με συνδεδεμένα άρθρα |
| Primary discovery source | GDELT DOC 2.0 |
| Additional context | RSS description/snippet, όπου υπάρχει |
| Orchestration | GitHub Actions, ημερήσια εκτέλεση |
| Backend processing | Python |
| AI | LLM API, μικρά batches, αρχικό `BATCH_SIZE = 30` |
| Event continuity | Μόνιμο `event_registry.json` και σταθερά IDs |
| Canonical storage | Ημερήσια JSON αρχεία σε Git repository |
| Derived datasets | Rolling windows 7 και 30 ημερών, manifest |
| Frontend | HTML/CSS/JavaScript και Globe.gl |
| Hosting | GitHub Pages |
| Audience | Αρχικά ένας προσωπικός χρήστης, χωρίς account/authentication |
| Languages | Αγγλικά δεδομένα, AI output και UI· ελληνικά για συνεργασία ανάπτυξης |
| Update cadence | Μία φορά ανά 24 ώρες αρχικά |

## 3. Εξωτερική τεχνική επαλήθευση

### 3.1 GDELT DOC 2.0

Η επίσημη τεκμηρίωση/ανακοίνωση του GDELT DOC 2.0 περιγράφει αναζήτηση με query operators και επιλογές ταξινόμησης. Το `HybridRel` συνδυάζει κειμενική συνάφεια με άλλα σήματα, ενώ το `DateDesc` ταξινομεί με βάση τη δημοσίευση. Η αρχική αναφορά επιλέγει αρχικά hybrid relevance και προτείνει δοκιμή με date ordering.

**Σχεδιαστική συνέπεια:**

- Ο collector πρέπει να έχει παραμετροποιήσιμο `sort` και όχι να ενσωματώσει μία επιλογή ως αμετάβλητο κανόνα.
- Η γεωγραφική κατανομή των queries και το whitelist είναι ευθύνη του pipeline, όχι του LLM.
- Η απάντηση GDELT πρέπει να περνά από adapter/normalization layer, επειδή το raw response δεν πρέπει να διαρρέει σε όλα τα υπόλοιπα modules.
- Πρέπει να διατηρούνται ξεχωριστά η χώρα προέλευσης του μέσου και η χώρα του γεγονότος.
- Το GDELT DOC 2.0 δεν πρέπει να αντιμετωπίζεται ως πλήρες κείμενο άρθρου. Το pipeline οφείλει να καταγράφει ποιο περιεχόμενο ήταν πράγματι διαθέσιμο.

Πηγή: [The GDELT Project — GDELT DOC 2.0 API Debuts](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/).

**Μη επαληθευμένο ακόμη με live integration test:** το ακριβές response shape που θα επιστρέφεται από τα queries που θα χρησιμοποιήσει το project, τα πραγματικά όρια μεγέθους query/records και η συμπεριφορά των operators για το επιλεγμένο whitelist. Αυτά πρέπει να επιβεβαιωθούν με fixture και μικρό live spike πριν κλειδωθούν οι ρυθμίσεις.

### 3.2 LLM provider και Flash-Lite

Η αρχική αναφορά προτείνει μοντέλο κατηγορίας Flash-Lite, αλλά δεν κλειδώνει provider ή model ID. Το `Gemini 2.0 Flash-Lite` δεν πρέπει να χρησιμοποιηθεί ως σημερινή προεπιλογή: η επίσημη σελίδα μοντέλου αναφέρει ότι αποσύρθηκε την 1η Ιουνίου 2026.

Στις πρόσφατες ανακοινώσεις/απαντήσεις της Google AI Developers αναφέρεται το `gemini-3.5-flash-lite` ως νεότερη επιλογή Flash-Lite για νέα integrations. Αυτό το καθιστά **υποψήφιο προς benchmark**, όχι αυτομάτως κλειδωμένη επιλογή. Η πραγματική διαθεσιμότητα, τα rate limits και η πρόσβαση στο free tier πρέπει να ελεγχθούν στο συγκεκριμένο AI Studio project.

Πηγές:

- [Google AI for Developers — Gemini 2.0 Flash-Lite model/deprecation page](https://ai.google.dev/gemini-api/docs/models/gemini-2.0-flash-lite).
- [Google AI Developers Forum — recommendation of Gemini 3.5 Flash-Lite for new projects](https://discuss.ai.google.dev/t/does-existing-gemini-2-5-flash-access-survive-a-billing-account-change/201155).
- [Gemini API — Getting started and structured output](https://ai.google.dev/gemini-api/docs/get-started).

**Σχεδιαστική συνέπεια:** δημιουργείται provider adapter και το `model_id` αποθηκεύεται σε config/metadata. Δεν επιτρέπεται η εξάρτηση όλης της εφαρμογής από ένα συγκεκριμένο model ID. Owner-approved Phase 1 χρησιμοποιεί μόνο deterministic mock, επομένως provider/model benchmark δεν είναι προϋπόθεση για αυτό το slice. Benchmark απαιτείται πριν από πραγματική LLM provider integration.

### 3.3 Structured output

Η τεκμηρίωση Gemini API περιγράφει structured output με JSON schema και ενσωμάτωση με Pydantic. Ακόμη κι όταν ο provider επιστρέφει JSON βάσει schema, το backend πρέπει να επαληθεύει ανεξάρτητα κάθε εγγραφή.

Πηγή: [Google AI for Developers — Getting started](https://ai.google.dev/gemini-api/docs/get-started).

**Σχεδιαστική συνέπεια:** η επιτυχία του API call δεν ισοδυναμεί με επιτυχημένο enrichment. Απαιτείται application-level validation για enums, nullability, article IDs, evidence και πλήθος απαντήσεων.

### 3.4 GitHub Actions και GitHub Pages

Οι επίσημες οδηγίες του GitHub υποστηρίζουν scheduled workflows και manual `workflow_dispatch`. Τα scheduled workflows εκτελούνται στο default branch. Το GitHub επισημαίνει ότι μπορεί να υπάρξουν καθυστερήσεις σε ώρες αιχμής και ότι σε public repository τα schedules απενεργοποιούνται αυτόματα μετά από 60 ημέρες χωρίς activity.

Επιπλέον, pushes που δημιουργούνται με το `GITHUB_TOKEN` δεν ξεκινούν νέο workflow run. Επομένως, το pipeline δεν πρέπει να βασίζεται στο ότι ένα commit δεδομένων θα ξεκινήσει δεύτερο Pages deployment workflow.

Πηγές:

- [GitHub Docs — Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows).
- [GitHub Docs — GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token).
- [GitHub Docs — Deploying your website automatically](https://docs.github.com/en/get-started/start-your-journey/deploying-your-website-automatically).

**Σχεδιαστική συνέπεια:** το ημερήσιο pipeline πρέπει είτε να εκτελεί και το Pages deployment μέσα στο ίδιο workflow run είτε να χρησιμοποιεί ρητά άλλη υποστηριζόμενη ροή. Το πακέτο προτείνει deployment στο ίδιο workflow μετά τη δημιουργία/επικύρωση των δεδομένων. Το workflow πρέπει να έχει ελάχιστα permissions και `workflow_dispatch` για χειροκίνητη δοκιμή.

### 3.5 Globe.gl και GeoJSON

Το Globe.gl βασίζεται σε Three.js/WebGL και παρέχει layers για polygons και arcs. Το polygon layer δέχεται GeoJSON geometries `Polygon` και `MultiPolygon`, ενώ παρέχει callbacks για click και hover.

Πηγές:

- [Globe.gl — official documentation](https://globe.gl/).
- [Globe.gl — GitHub README/API](https://github.com/vasturiano/globe.gl/blob/master/README.md).

Η Natural Earth διαθέτει country boundary datasets με κωδικούς χωρών και ξεχωριστά map units. Η τρέχουσα σελίδα λήψεων που ελέγχθηκε εμφανίζει έκδοση 5.1.1 και επισημαίνει ότι οι προεπιλεγμένες οριοθετήσεις ακολουθούν de facto έλεγχο εδάφους.

Πηγή για το DECIDED 110m dataset: [Natural Earth — 110m Cultural Vectors](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/).

**Εγκεκριμένη απόφαση:** το MVP pin-arει Natural Earth `Admin 0 – Countries`, έκδοση `5.1.1`, scale `110m`. Η πολιτική D-09 χρησιμοποιεί το default de-facto representation του pinned dataset, με ειδικό Kosovo alias όπου υπάρχει αντίστοιχο feature και χωρίς αυθαίρετα polygons για unmapped entities/EU/INT.

**Σχεδιαστική συνέπεια:** το dataset και η mapping policy πρέπει να εμφανίζονται στα fixtures/repository. Η διαθεσιμότητα country polygon δεν προσδιορίζεται με πρόχειρη υπόθεση από το event country code.

## 4. Συμπεράσματα για το MVP

1. Το MVP πρέπει να αποδεικνύει end-to-end τη ροή GDELT → normalization → AI enrichment → validation → JSON → web list πριν κατασκευαστεί η 3D υδρόγειος.
2. Η raw συλλογή και το AI enrichment πρέπει να είναι ανεξάρτητα. Το AI δεν αλλάζει τίτλο, URL, domain ή publication timestamp.
3. Το Event Registry είναι διαχρονικό state και απαιτεί idempotent update strategy.
4. Τα daily JSON είναι canonical records. Τα rolling windows και το manifest είναι derived artifacts και πρέπει να αναδημιουργούνται.
5. Η αξιοπιστία πρέπει να παρουσιάζεται ως ένδειξη κάλυψης/διασταύρωσης και όχι ως απόδειξη αλήθειας.
6. Ο browser διαβάζει μόνο στατικά αρχεία. Κανένα LLM key ή GitHub write token δεν φτάνει στο frontend.
7. Ο μηδενικός προϋπολογισμός παραμένει στόχος, όχι εγγύηση. Ειδικά το free tier του LLM και τα όρια Actions/Pages χρειάζονται επιβεβαίωση για τον συγκεκριμένο λογαριασμό/repository.

## 5. Ανοικτά ερευνητικά θέματα

| Θέμα | Γιατί παραμένει ανοικτό | Πότε πρέπει να κλείσει |
|---|---|---|
| LLM provider/model | Δεν έχει γίνει benchmark ούτε account-level quota check | Πριν από real LLM integration |
| GDELT query limits | Το αρχικό όριο URL και τα max records δεν έχουν πειραματικά επιβεβαιωθεί | Πριν από οποιοδήποτε approved live GDELT run |
| GDELT publication timestamp | Δεν έχει επαληθευτεί response field που να είναι πραγματικό publication timestamp· το `seendate` δεν χρησιμοποιείται ως υποκατάστατο | Πριν από live-to-canonical acceptance |
| Whitelist | Δεν έχει δοθεί τελικός κατάλογος domains/RSS URLs | Πριν από ολοκλήρωση Phase 2 |
| Source independence | Το D-04 schema είναι DECIDED, αλλά το D-02 registry/relationships παραμένουν OPEN | Πριν από reliability scoring |
| Importance formula | Το D-05 είναι PROVISIONAL και απαιτεί approved fixtures | Πριν από UI scoring |
| Reliability precedence | Το D-06 είναι PROVISIONAL και απαιτεί approved fixtures | Πριν από UI scoring |
| LLM quota/cost | Η account-level επιβεβαίωση του free/paid limit είναι OPEN | Πριν από live production run |
| Pipeline failure threshold | Το 20% είναι PROVISIONAL candidate μόνο | Μετά από πραγματικά pipeline evidence |
| Cron/UTC schedule | Το exact cron/execution time είναι OPEN | Phase 8 |

## 6. Πηγές

Οι παραπάνω σύνδεσμοι είναι πρωτογενής τεχνική τεκμηρίωση ή σελίδες των παρόχων. Η διαθεσιμότητα και τα όρια υπηρεσιών πρέπει να ελέγχονται ξανά πριν από την ενεργοποίηση της παραγωγικής εκτέλεσης.
