# Global News Globe — Project Docs

Το πακέτο αυτό μετατρέπει την τεχνική αναφορά v2.0 του Global News Globe σε δομή εργασίας τύπου VibeWorkflow.

## Σειρά χρήσης

1. `docs/research-GlobalNewsGlobe.md` — καταγεγραμμένο research και τεχνική επαλήθευση.
2. `docs/PRD-GlobalNewsGlobe-MVP.md` — προϊόν, MVP, requirements και acceptance criteria.
3. `docs/TechDesign-GlobalNewsGlobe-MVP.md` — stack, αρχιτεκτονική, μοντέλα δεδομένων και interfaces.
4. `docs/BUILD_PLAN-GlobalNewsGlobe.md` — κάθετες φάσεις υλοποίησης με Definition of Done.
5. `docs/NEXT_STEP_PROMPT.md` — έτοιμα prompts για plan mode και υλοποίηση μίας εγκεκριμένης φάσης.
6. `AGENTS.md`, `MEMORY.md`, `REVIEW-CHECKLIST.md` και `agent_docs/` — μόνιμο context για coding assistant.

## Κατάσταση

**Documentation baseline — όχι implementation.** Δεν έχει δημιουργηθεί εφαρμογικός κώδικας, δεν έχει γίνει live API integration και δεν έχει εκτελεστεί test suite. Τα έγγραφα είναι η βάση για review και κλείδωμα αποφάσεων πριν από το πρώτο implementation plan.

## Πριν από την πρώτη υλοποίηση

Διάβασε πρώτα το `docs/DECISIONS.md`. Τα θέματα με κατάσταση `BLOCKING` πρέπει να επιλυθούν ή να εγκριθούν ρητά. Μην αφήσεις τον coding agent να επιλέξει μόνος του provider, scoring weights, πολιτική γεωγραφικών οντοτήτων ή πολιτική δημοσίευσης.

## Project naming

- Folder/repository: `global-news-globe`
- Application: `Global News Globe`
- MVP version: `1.0`
